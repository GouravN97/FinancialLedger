"""Security tests through HTTP: NFR-9, NFR-11 and NFR-13 (TQ-9)."""

import re
import sqlite3
import uuid

import pytest

from app.ledger.service import LedgerService
from tests.support.api import add_admin, revoke_admin
from tests.support.http import (
    balance,
    error_code,
    keyed,
    make_wallet,
    new_key,
    transfer,
)

SOME_ID = str(uuid.uuid4())
# Only the admin endpoints of release 1.0; add the FX rate route if FR-6 is built.
ADMIN_ENDPOINTS = [
    ("GET", "/admin/reconciliation", None),
    ("POST", f"/transactions/{SOME_ID}/reversal", {"reason": "test"}),
]
LEAKS = re.compile(
    r"Traceback|File \"|\.py\b|\bSELECT\b|\bINSERT\b|\bUPDATE\b|\bDELETE FROM\b|sqlite|"
    r"OperationalError|IntegrityError|[A-Za-z]:\\|/(home|Users|usr|tmp|var|app)/", re.IGNORECASE)


# ---------- NFR-9: administrator authentication ----------

@pytest.mark.parametrize(("method", "path", "body"), ADMIN_ENDPOINTS)
@pytest.mark.parametrize("credential", ["missing", "wrong", "revoked"])
def test_admin_endpoint_rejects_bad_credentials(client, api_db, method, path, body, credential):
    headers = keyed()
    if credential == "wrong":
        add_admin(api_db)  # a real key exists, but a different one is sent
        headers["X-Admin-Key"] = "wrong-" + uuid.uuid4().hex
    elif credential == "revoked":
        admin_id, admin_key = add_admin(api_db)
        revoke_admin(api_db, admin_id)
        headers["X-Admin-Key"] = admin_key
    response = client.request(method, path, json=body, headers=headers)
    assert (response.status_code, error_code(response)) == (401, "UNAUTHORIZED")


def test_authentication_comes_before_the_idempotency_lookup(client, admin):
    source = make_wallet(client, "Asha", amount=50000)
    dest = make_wallet(client, "Ravi")
    transaction_id = transfer(client, source, dest, 100).json()["transaction"]["id"]
    path, key = f"/transactions/{transaction_id}/reversal", new_key("reversal")
    done = client.post(path, json={"reason": "test"}, headers={**admin["headers"], **keyed(key)})
    assert done.status_code == 201
    replay = client.post(path, json={"reason": "test"},
                         headers={"X-Admin-Key": "wrong-" + uuid.uuid4().hex, **keyed(key)})
    assert (replay.status_code, error_code(replay)) == (401, "UNAUTHORIZED")


def test_admin_key_never_appears_in_responses_or_stored_records(client, admin, api_db):
    source = make_wallet(client, "Asha", amount=50000)
    dest = make_wallet(client, "Ravi")
    transaction_id = transfer(client, source, dest, 100).json()["transaction"]["id"]
    key = admin["headers"]["X-Admin-Key"]
    responses = [
        client.post(f"/transactions/{transaction_id}/reversal", json={"reason": "test"},
                    headers={**admin["headers"], **keyed()}),
        client.get("/admin/reconciliation", headers=admin["headers"]),
    ]
    assert all(key not in r.text for r in responses)
    conn = sqlite3.connect(api_db)
    try:
        assert key not in "\n".join(conn.iterdump())  # NFR-10
    finally:
        conn.close()


# ---------- NFR-11: validation and unknown fields ----------

@pytest.fixture
def world(client, admin):
    source = make_wallet(client, "Asha", amount=50000)
    dest = make_wallet(client, "Ravi")
    transaction_id = transfer(client, source, dest, 100).json()["transaction"]["id"]
    account_id = client.post("/accounts", json={"name": "Meena"}).json()["id"]
    return {"source": source, "dest": dest, "tx": transaction_id, "account": account_id}


def valid_posts(world):
    """Each POST endpoint with a body that would be accepted."""
    return {
        "account": ("/accounts", {"name": "Asha"}),
        "wallet": (f"/accounts/{world['account']}/wallets", {"currency": "USD"}),
        "deposit": (f"/wallets/{world['source']}/deposits", {"amount_minor": 100}),
        "transfer": ("/transfers", {"source_wallet_id": world["source"],
                                    "destination_wallet_id": world["dest"], "amount_minor": 100}),
        "reversal": (f"/transactions/{world['tx']}/reversal", {"reason": "test"}),
    }


def assert_validation_error(response):
    assert response.status_code == 400, response.text
    assert error_code(response) == "VALIDATION_ERROR"


@pytest.mark.parametrize("endpoint", ["account", "wallet", "deposit", "transfer", "reversal"])
def test_unknown_json_field_is_400(client, admin, world, endpoint):
    path, body = valid_posts(world)[endpoint]
    response = client.post(path, json=body | {"surprise": 1}, headers={**admin["headers"], **keyed()})
    assert_validation_error(response)
    assert balance(client, world["source"]) == 49900  # nothing moved


@pytest.mark.parametrize(("endpoint", "field", "value"), [
    ("account", "name", ""),
    ("account", "name", "x" * 101),
    ("account", "name", 7),
    ("wallet", "currency", "GBP"),
    ("wallet", "currency", "inr"),
    *[(endpoint, "amount_minor", value)
      for endpoint in ("deposit", "transfer")
      for value in (0, -1, 100_000_001, 100.0, 1.5, "100", True, None)],
    ("transfer", "source_wallet_id", "not-a-uuid"),
    ("transfer", "destination_wallet_id", 42),
    ("reversal", "reason", ""),
    ("reversal", "reason", "x" * 201),
])
def test_out_of_range_value_is_400(client, admin, world, endpoint, field, value):
    path, body = valid_posts(world)[endpoint]
    response = client.post(path, json=body | {field: value}, headers={**admin["headers"], **keyed()})
    assert_validation_error(response)


@pytest.mark.parametrize("params", [
    {"limit": 0}, {"limit": 501}, {"limit": "ten"}, {"after_id": -1}, {"after_id": "x"}])
def test_bad_paging_parameter_is_400(client, world, params):
    assert_validation_error(client.get(f"/wallets/{world['source']}/entries", params=params))


@pytest.mark.parametrize("bad_key", ["short", "x" * 129, "has spaces in it"])
def test_malformed_idempotency_key_is_400(client, world, bad_key):
    path, body = valid_posts(world)["transfer"]
    assert_validation_error(client.post(path, json=body, headers={"Idempotency-Key": bad_key}))


# ---------- NFR-13: errors leak nothing ----------

def assert_no_leak(response):
    assert not LEAKS.search(response.text), response.text
    error = response.json()["error"]
    assert set(error) == {"code", "message"}


@pytest.mark.parametrize(("method", "path", "options"), [
    ("GET", "/wallets/not-a-uuid", {}),
    ("GET", f"/wallets/{SOME_ID}", {}),
    ("GET", f"/transactions/{SOME_ID}", {}),
    ("GET", "/admin/reconciliation", {}),
    ("POST", "/accounts", {"content": b"{not json", "headers": {"Content-Type": "application/json"}}),
    ("POST", "/accounts", {"json": {}}),
    ("POST", "/transfers", {"json": {"amount_minor": "100"}}),
])
def test_client_error_leaks_nothing(client, method, path, options):
    response = client.request(method, path, **options)
    assert 400 <= response.status_code < 500, response.text
    assert_no_leak(response)


def test_unexpected_failure_leaks_nothing(client, monkeypatch):
    def explode(*args, **kwargs):
        raise sqlite3.OperationalError("SELECT * FROM wallets failed at /home/ledger/app/db.py")

    monkeypatch.setattr(LedgerService, "get_wallet", explode)
    response = client.get(f"/wallets/{SOME_ID}")
    assert response.status_code == 500
    assert_no_leak(response)
