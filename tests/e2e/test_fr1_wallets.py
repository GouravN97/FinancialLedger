"""FR-1 through HTTP: accounts, wallets, deposits and balances (TQ-3)."""

import uuid

from tests.support.http import balance, error_code, keyed


def test_create_account_wallet_deposit_and_read_balance(client):
    account = client.post("/accounts", json={"name": "Asha"})
    assert account.status_code == 201
    assert uuid.UUID(account.json()["id"]).version == 4

    wallet = client.post(f"/accounts/{account.json()['id']}/wallets", json={"currency": "INR"})
    assert wallet.status_code == 201
    assert wallet.json()["balance_minor"] == 0
    wallet_id = wallet.json()["id"]

    deposit = client.post(f"/wallets/{wallet_id}/deposits", json={"amount_minor": 50000},
                          headers=keyed())
    assert deposit.status_code == 201
    assert deposit.json()["transaction"]["type"] == "DEPOSIT"
    assert sorted(e["direction"] for e in deposit.json()["entries"]) == ["CREDIT", "DEBIT"]
    assert balance(client, wallet_id) == 50000


def test_second_wallet_in_the_same_currency_is_409(client):
    account_id = client.post("/accounts", json={"name": "Asha"}).json()["id"]
    path = f"/accounts/{account_id}/wallets"
    assert client.post(path, json={"currency": "INR"}).status_code == 201
    again = client.post(path, json={"currency": "INR"})
    assert again.status_code == 409
    assert error_code(again) == "WALLET_EXISTS"


def test_unknown_wallet_is_404_and_bad_id_is_400(client):
    missing = client.get(f"/wallets/{uuid.uuid4()}")
    assert (missing.status_code, error_code(missing)) == (404, "WALLET_NOT_FOUND")
    bad = client.get("/wallets/not-a-uuid")
    assert (bad.status_code, error_code(bad)) == (400, "VALIDATION_ERROR")
