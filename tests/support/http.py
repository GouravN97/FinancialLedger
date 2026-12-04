"""Small HTTP helpers shared by the end-to-end tests."""

import uuid


def new_key(label="e2e"):
    """A fresh, valid Idempotency-Key (Section 3.4)."""
    return f"{label}-{uuid.uuid4().hex}"


def keyed(key=None):
    return {"Idempotency-Key": key or new_key()}


def error_code(response):
    return response.json()["error"]["code"]


def make_wallet(client, name="Asha", currency="INR", amount=0):
    """Create an account and wallet through HTTP, optionally funded."""
    account = client.post("/accounts", json={"name": name})
    assert account.status_code == 201, account.text
    wallet = client.post(f"/accounts/{account.json()['id']}/wallets", json={"currency": currency})
    assert wallet.status_code == 201, wallet.text
    wallet_id = wallet.json()["id"]
    if amount:
        deposit = client.post(f"/wallets/{wallet_id}/deposits", json={"amount_minor": amount},
                              headers=keyed())
        assert deposit.status_code == 201, deposit.text
    return wallet_id


def balance(client, wallet_id):
    response = client.get(f"/wallets/{wallet_id}")
    assert response.status_code == 200, response.text
    return response.json()["balance_minor"]


def transfer(client, source, destination, amount, key=None):
    return client.post("/transfers", headers=keyed(key), json={
        "source_wallet_id": source, "destination_wallet_id": destination, "amount_minor": amount})
