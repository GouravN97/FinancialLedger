#!/usr/bin/env python3
"""local-check (SK-5): install, build, test, start the server, call /health.

Usage
    python skills/local-check/scripts/local_check.py [--skip-install] [--skip-tests]

Exit code 0 when no step failed. Never prints the generated admin key (C-6).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
DEPENDENCIES = ("pytest", "pytest-cov", "ruff", "fastapi", "uvicorn", "httpx")
# The app factory agreed with the API owner: app.api.create_app(db_path)
SERVE = ("import sys, uvicorn; from app.api import create_app; "
         "uvicorn.run(create_app(sys.argv[1]), host='127.0.0.1', port=int(sys.argv[2]))")
STARTUP_TIMEOUT_S = 30


def run_command(args: list[str], env: dict, timeout: int = 600) -> tuple[bool, str]:
    try:
        proc = subprocess.run(args, cwd=REPO_ROOT, env=env, capture_output=True, text=True,
                              timeout=timeout, check=False)
    except (OSError, subprocess.TimeoutExpired) as err:
        return False, type(err).__name__
    lines = (proc.stdout + proc.stderr).strip().splitlines()
    return proc.returncode == 0, lines[-1][:300] if lines else ""


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def create_database(path: Path, admin_key: str, env: dict) -> tuple[bool, str]:
    """Migrate a new database and register the key's hash (NFR-9).

    Runs in a child process so this script needs nothing from the app itself.
    """
    code = (
        "import sys\n"
        "from app.db.connection import init_db\n"
        "conn = init_db(sys.argv[1])\n"
        "conn.execute('INSERT INTO admin_keys (id, name, key_hash) VALUES (?, ?, ?)',"
        " (sys.argv[2], 'local-check', sys.argv[3]))\n"
        "conn.close()\n"
    )
    digest = hashlib.sha256(admin_key.encode()).hexdigest()
    return run_command([sys.executable, "-c", code, str(path), str(uuid.uuid4()), digest], env, 60)


def get_health(base_url: str) -> tuple[int, dict]:
    # An empty ProxyHandler keeps the call on this machine even if a proxy is configured.
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(f"{base_url}/health", timeout=10) as response:
            status, raw = response.status, response.read()
    except urllib.error.HTTPError as err:
        status, raw = err.code, err.read()
    try:
        body = json.loads(raw)
    except ValueError:
        body = {}
    return status, body if isinstance(body, dict) else {}


def judge_health(status: int, body: dict) -> tuple[bool, str]:
    if status == 200 and body == {"status": "ok"}:
        return True, '200 {"status": "ok"}'
    error = body.get("error")
    if status == 503 and isinstance(error, dict) and error.get("code") == "SERVICE_UNAVAILABLE":
        return False, "503 SERVICE_UNAVAILABLE: the server is up but its health check failed"
    return False, f"unexpected answer: HTTP {status}"


def check_server(env: dict, record, serve: str = SERVE) -> None:
    """Steps 4 and 5: start the server on a temporary database and call /health."""
    with tempfile.TemporaryDirectory(prefix="local-check-", ignore_cleanup_errors=True) as folder:
        db_path = Path(folder) / "ledger.db"
        admin_key = secrets.token_urlsafe(32)
        env = env | {"LEDGER_DB_PATH": str(db_path), "LEDGER_ADMIN_KEY": admin_key}
        ok, detail = create_database(db_path, admin_key, env)
        if not ok:
            record("server", "FAIL", f"could not create the database: {detail}")
            record("health", "SKIP", "no server")
            return
        port = free_port()
        log_path = Path(folder) / "server.log"
        with log_path.open("w", encoding="utf-8") as log:
            server = subprocess.Popen([sys.executable, "-c", serve, str(db_path), str(port)],
                                      cwd=REPO_ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
            try:
                answer, deadline = None, time.monotonic() + STARTUP_TIMEOUT_S
                while answer is None and server.poll() is None and time.monotonic() < deadline:
                    try:
                        answer = get_health(f"http://127.0.0.1:{port}")
                    except OSError:  # not listening yet
                        time.sleep(0.2)
                if answer is None:
                    log.flush()
                    tail = log_path.read_text(encoding="utf-8", errors="replace").strip().splitlines()
                    detail = tail[-1][:300] if tail else "no answer"
                    record("server", "FAIL", detail.replace(admin_key, "[redacted]"))
                    record("health", "SKIP", "no server")
                else:
                    record("server", "PASS", f"listening on 127.0.0.1:{port}")
                    ok, detail = judge_health(*answer)
                    record("health", "PASS" if ok else "FAIL", detail)
            finally:
                server.kill()
                server.wait(timeout=30)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the SK-5 local check.")
    parser.add_argument("--skip-install", action="store_true")
    parser.add_argument("--skip-tests", action="store_true")
    args = parser.parse_args(argv)

    results = []

    def record(step: str, status: str, detail: str = ""):
        results.append(status)
        print(f"{status:4}  {step:8} {detail}", flush=True)

    env = {k: v for k, v in os.environ.items() if k not in ("LEDGER_DB_PATH", "LEDGER_ADMIN_KEY")}

    def command_step(step: str, command: list[str], skip: bool = False):
        if skip:
            record(step, "SKIP", "skipped by option")
            return
        ok, detail = run_command(command, env)
        record(step, "PASS" if ok else "FAIL", detail)

    command_step("install", [sys.executable, "-m", "pip", "install", "-q", *DEPENDENCIES],
                 args.skip_install)
    command_step("build", [sys.executable, "-m", "compileall", "-q", "app", "scripts", "skills"])
    command_step("tests", [sys.executable, "-m", "pytest", "-q"], args.skip_tests)
    check_server(env, record)

    if "FAIL" in results:
        print("result: FAIL")
        return 1
    print("result: PASS (with skipped steps)" if "SKIP" in results else "result: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
