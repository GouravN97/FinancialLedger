"""FR-2 through HTTP: idempotent transfers (TQ-3)."""

from tests.support.http import balance, error_code, make_wallet, new_key, transfer


def pair(client, amount=50000):
    return make_wallet(client, "Asha", amount=amount), make_wallet(client, "Ravi")


def test_transfer_is_201_with_entries_and_balances(client):
    source, dest = pair(client)
    response = transfer(client, source, dest, 10000)
    assert response.status_code == 201
    assert response.json()["transaction"]["type"] == "TRANSFER"
    assert len(response.json()["entries"]) == 2
    assert response.json()["balances"] == {source: 40000, dest: 10000}
    assert "Idempotent-Replayed" not in response.headers


def test_retry_with_the_same_key_is_replayed(client):
    source, dest = pair(client)
    key = new_key()
    first = transfer(client, source, dest, 10000, key)
    again = transfer(client, source, dest, 10000, key)
    assert (first.status_code, again.status_code) == (201, 201)
    assert again.json() == first.json()
    assert again.headers["Idempotent-Replayed"] == "true"
    assert (balance(client, source), balance(client, dest)) == (40000, 10000)


def test_same_key_with_a_different_body_is_409(client):
    source, dest = pair(client)
    key = new_key()
    assert transfer(client, source, dest, 10000, key).status_code == 201
    reused = transfer(client, source, dest, 20000, key)
    assert (reused.status_code, error_code(reused)) == (409, "IDEMPOTENCY_KEY_REUSED")
    assert balance(client, source) == 40000


def test_missing_key_is_400(client):
    source, dest = pair(client)
    response = client.post("/transfers", json={
        "source_wallet_id": source, "destination_wallet_id": dest, "amount_minor": 10000})
    assert (response.status_code, error_code(response)) == (400, "IDEMPOTENCY_KEY_REQUIRED")
    assert balance(client, source) == 50000


def test_insufficient_funds_is_422_and_stored_with_the_key(client):
    source, dest = pair(client, amount=5000)
    key = new_key()
    first = transfer(client, source, dest, 10000, key)
    assert (first.status_code, error_code(first)) == (422, "INSUFFICIENT_FUNDS")
    again = transfer(client, source, dest, 10000, key)
    assert again.status_code == 422
    assert again.headers["Idempotent-Replayed"] == "true"
    assert (balance(client, source), balance(client, dest)) == (5000, 0)
