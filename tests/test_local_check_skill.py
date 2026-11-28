"""Automated evals for the local-check skill (SK-5, SK-8, TQ-7).

A stand-in server answers /health, so these test the skill, not the API.
"""

import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "local-check" / "scripts" / "local_check.py"

STAND_IN = """
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        body = {body!r}.encode()
        self.send_response({status})
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

HTTPServer(("127.0.0.1", int(sys.argv[2])), Handler).serve_forever()
"""


@pytest.fixture(scope="module")
def skill():
    spec = importlib.util.spec_from_file_location("local_check", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_server_check(skill, serve):
    results = {}
    skill.check_server({k: v for k, v in __import__("os").environ.items()},
                       lambda step, status, detail="": results.update({step: (status, detail)}), serve)
    return results


@pytest.mark.parametrize(("status", "body", "expected", "text"), [
    (200, '{"status": "ok"}', "PASS", "200"),
    (503, '{"error": {"code": "SERVICE_UNAVAILABLE", "message": "x"}}', "FAIL", "SERVICE_UNAVAILABLE"),
    (200, '{"status": "bad"}', "FAIL", "unexpected"),
    (500, "oops", "FAIL", "unexpected"),
])
def test_health_answers(skill, status, body, expected, text):
    results = run_server_check(skill, STAND_IN.format(status=status, body=body))
    assert results["server"][0] == "PASS", results
    assert results["health"][0] == expected
    assert text in results["health"][1]


def test_server_that_crashes_fails_without_printing_the_key(skill):
    serve = "import os, sys; sys.exit('boom ' + os.environ['LEDGER_ADMIN_KEY'])"
    results = run_server_check(skill, serve)
    assert results["server"] == ("FAIL", "boom [redacted]")
    assert results["health"][0] == "SKIP"
