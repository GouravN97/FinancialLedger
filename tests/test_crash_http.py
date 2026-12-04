"""Crash test through HTTP (TQ-12, NFR-5).

Starts Uvicorn in a subprocess, makes a transfer, kills the process right
after the 201, restarts it and checks that nothing acknowledged was lost.
"""

import contextlib
import json
import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

from app.db.connection import init_db
from tests.support.api import APP_FACTORY, APP_MODULE, load_app_factory
from tests.test_durability import assert_committed_transfer_survived

REPO_ROOT = Path(__file__).resolve().parents[1]
SERVE = (f"import sys, uvicorn; from {APP_MODULE} import {APP_FACTORY}; "
         f"uvicorn.run({APP_FACTORY}(sys.argv[1]), host='127.0.0.1', port=int(sys.argv[2]))")
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # stay on this machine


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def call(base, method, path, body=None, key=None):
    headers = {"Content-Type": "application/json"} | ({"Idempotency-Key": key} if key else {})
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(base + path, data=data, method=method, headers=headers)
    with OPENER.open(request, timeout=10) as response:
        return response.status, json.loads(response.read()), response.headers


@contextlib.contextmanager
def running_server(db_path, log_path):
    port = free_port()
    base = f"http://127.0.0.1:{port}"
    with log_path.open("a") as log:
        server = subprocess.Popen([sys.executable, "-c", SERVE, str(db_path), str(port)],
                                  cwd=REPO_ROOT, stdout=log, stderr=subprocess.STDOUT,
                                  env=os.environ | {"LEDGER_DB_PATH": str(db_path)})
        try:
            deadline = time.monotonic() + 30
            while True:
                assert server.poll() is None, f"server exited:\n{log_path.read_text()}"
                try:
                    call(base, "GET", "/health")
                    break
                except urllib.error.HTTPError:
                    raise
                except OSError:
                    assert time.monotonic() < deadline, "server did not start in 30 s"
                    time.sleep(0.2)
            yield base, server
        finally:
            server.kill()
            server.wait(timeout=30)


def test_transfer_survives_killing_the_server_after_the_201(tmp_path):
    load_app_factory()  # skips until the API is merged
    db, log = tmp_path / "crash-http.db", tmp_path / "server.log"
    init_db(db).close()
    key = f"crash-{uuid.uuid4().hex}"

    with running_server(db, log) as (base, server):
        wallets = []
        for name in ("Asha", "Ravi"):
            _, account, _ = call(base, "POST", "/accounts", {"name": name})
            _, wallet, _ = call(base, "POST", f"/accounts/{account['id']}/wallets", {"currency": "INR"})
            wallets.append(wallet["id"])
        a, b = wallets
        call(base, "POST", f"/wallets/{a}/deposits", {"amount_minor": 50000}, f"dep-{uuid.uuid4().hex}")
        body = {"source_wallet_id": a, "destination_wallet_id": b, "amount_minor": 10000}
        status, first, _ = call(base, "POST", "/transfers", body, key)
        server.kill()  # straight after the 201, no shutdown handling
        assert status == 201

    info = {"a": a, "b": b, "tx": first["transaction"]["id"]}
    with running_server(db, log) as (base, _):
        assert call(base, "GET", f"/transactions/{info['tx']}")[1]["id"] == info["tx"]
        assert call(base, "GET", f"/wallets/{a}")[1]["balance_minor"] == 40000
        assert call(base, "GET", f"/wallets/{b}")[1]["balance_minor"] == 10000
        status, again, headers = call(base, "POST", "/transfers", body, key)
        assert (status, again, headers["Idempotent-Replayed"]) == (201, first, "true")
    assert_committed_transfer_survived(db, info, key)
