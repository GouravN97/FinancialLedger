"""NFR-21: every endpoint documents an example request and response, and the examples are true."""

from app import openapi_docs as ex
from tests.support.http import keyed, make_wallet, transfer


def operations(client):
    spec = client.get("/openapi.json").json()
    return [(method, path, op) for path, ops in spec["paths"].items() for method, op in ops.items()]


def test_every_operation_has_a_success_and_an_error_example(client):
    for method, path, op in operations(client):
        responses = op["responses"]
        ok = [s for s in responses if s.startswith("2")]
        assert ok, f"{method} {path}: no success response"
        assert all("example" in responses[s]["content"]["application/json"] for s in ok), \
            f"{method} {path}: success response without an example"

        errors = [s for s in responses if s[0] in "45"]
        assert errors, f"{method} {path}: no error response documented"
        for status in errors:
            examples = responses[status]["content"]["application/json"]["examples"]
            for example in examples.values():
                assert set(example["value"]) == {"error"}, f"{method} {path} {status}"  # NFR-13 format
                assert set(example["value"]["error"]) == {"code", "message"}


def test_post_operations_have_a_request_example(client):
    for method, path, op in operations(client):
        if method == "post":
            assert "example" in op["requestBody"]["content"]["application/json"], path


def test_fastapis_422_validation_body_is_not_documented(client):
    """Bad input is 400 VALIDATION_ERROR here (NFR-11); FastAPI's 422 body never appears."""
    spec = client.get("/openapi.json").json()
    assert "HTTPValidationError" not in str(spec)
    for _method, path, op in operations(client):
        if "422" in op["responses"]:
            codes = op["responses"]["422"]["content"]["application/json"]["examples"]
            assert codes and all(c != "VALIDATION_ERROR" for c in codes), path


def test_examples_have_the_same_fields_as_real_responses(client, admin):
    """If a response gains or loses a field, the documentation must change with it."""
    def same_shape(real, example, where):
        assert set(real) == set(example), where

    account = client.post("/accounts", json={"name": "Asha"})
    same_shape(account.json(), ex.ACCOUNT, "POST /accounts")

    wallet = client.post(f"/accounts/{account.json()['id']}/wallets", json={"currency": "INR"})
    same_shape(wallet.json(), ex.NEW_WALLET, "POST /accounts/{id}/wallets")
    wallet_id = wallet.json()["id"]

    deposit = client.post(f"/wallets/{wallet_id}/deposits", json={"amount_minor": 50000}, headers=keyed())
    same_shape(deposit.json(), ex.DEPOSIT, "deposit")
    same_shape(deposit.json()["transaction"], ex.DEPOSIT["transaction"], "deposit transaction")
    same_shape(deposit.json()["entries"][0], ex.DEPOSIT["entries"][0], "deposit entry")

    same_shape(client.get(f"/wallets/{wallet_id}").json(), ex.WALLET, "GET /wallets/{id}")

    other = make_wallet(client, "Ravi")
    moved = transfer(client, wallet_id, other, 10000)
    same_shape(moved.json(), ex.TRANSFER, "POST /transfers")
    same_shape(moved.json()["transaction"], ex.TRANSFER["transaction"], "transfer transaction")
    tx_id = moved.json()["transaction"]["id"]

    entries = client.get(f"/wallets/{wallet_id}/entries").json()
    same_shape(entries, ex.ENTRIES, "GET /wallets/{id}/entries")
    same_shape(entries["entries"][0], ex.ENTRIES["entries"][0], "history entry")

    tx = client.get(f"/transactions/{tx_id}").json()
    same_shape(tx, ex.TRANSACTION, "GET /transactions/{id}")
    same_shape(tx["entries"][0], ex.TRANSACTION["entries"][0], "transaction entry")

    reversal = client.post(f"/transactions/{tx_id}/reversal", json={"reason": "entered twice"},
                           headers={**admin["headers"], **keyed()})
    assert reversal.status_code == 201, reversal.text
    same_shape(reversal.json(), ex.REVERSAL, "POST /transactions/{id}/reversal")

    report = client.get("/admin/reconciliation", headers=admin["headers"]).json()
    same_shape(report, ex.RECONCILIATION, "GET /admin/reconciliation")
    same_shape(report["checks"], ex.RECONCILIATION["checks"], "reconciliation checks")
