"""API pieces not covered elsewhere: health, error format, OpenAPI, startup (SK-5, NFR-21, NFR-13)."""

import pytest

from tests.support.api import load_app_factory
from tests.support.http import error_code

SRS_ROUTES = {
    ("get", "/health"),
    ("post", "/accounts"),
    ("post", "/accounts/{account_id}/wallets"),
    ("get", "/wallets/{wallet_id}"),
    ("post", "/wallets/{wallet_id}/deposits"),
    ("post", "/transfers"),
    ("get", "/wallets/{wallet_id}/entries"),
    ("get", "/transactions/{transaction_id}"),
    ("post", "/transactions/{transaction_id}/reversal"),
    ("get", "/admin/reconciliation"),
}


def test_health_is_ok(client):
    response = client.get("/health")
    assert (response.status_code, response.json()) == (200, {"status": "ok"})


def test_unknown_route_uses_the_error_format(client):
    response = client.get("/no-such-thing")
    assert (response.status_code, error_code(response)) == (404, "NOT_FOUND")
    assert set(response.json()["error"]) == {"code", "message"}


def test_openapi_lists_every_release_route_with_examples(client):
    spec = client.get("/openapi.json").json()
    served = {(method, path) for path, ops in spec["paths"].items() for method in ops}
    assert SRS_ROUTES <= served
    for path, ops in spec["paths"].items():
        for method, op in ops.items():
            assert op.get("summary"), f"{method} {path} has no summary"
            if method == "post":
                assert "example" in op["requestBody"]["content"]["application/json"], path


def test_app_refuses_to_start_without_a_database(monkeypatch):
    create_app = load_app_factory()
    monkeypatch.delenv("LEDGER_DB_PATH", raising=False)
    with pytest.raises(RuntimeError, match="LEDGER_DB_PATH"):
        create_app()


def test_admin_key_tool_create_list_revoke(api_db, client, capsys):
    from app.admin_keys import main

    assert main(["--db", str(api_db), "create", "--name", "Vishudha"]) == 0
    out = capsys.readouterr().out
    admin_id = out.split("admin id: ")[1].split()[0]
    key = out.split("(shown once, store it safely): ")[1].strip()
    assert client.get("/admin/reconciliation", headers={"X-Admin-Key": key}).status_code == 200

    assert main(["--db", str(api_db), "list"]) == 0
    listing = capsys.readouterr().out
    assert admin_id in listing and "active" in listing and key not in listing  # NFR-10

    assert main(["--db", str(api_db), "revoke", admin_id]) == 0
    capsys.readouterr()
    assert client.get("/admin/reconciliation", headers={"X-Admin-Key": key}).status_code == 401
    assert main(["--db", str(api_db), "revoke", admin_id]) == 1  # already revoked
