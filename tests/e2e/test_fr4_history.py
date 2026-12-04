"""FR-4 through HTTP: history, transaction read and reversal (TQ-3)."""

from tests.support.http import balance, error_code, keyed, make_wallet, transfer


def reverse(client, transaction_id, headers, reason="entered twice"):
    return client.post(f"/transactions/{transaction_id}/reversal", json={"reason": reason},
                       headers={**headers, **keyed()})


def posted_transfer(client):
    source = make_wallet(client, "Asha", amount=50000)
    dest = make_wallet(client, "Ravi")
    response = transfer(client, source, dest, 10000)
    assert response.status_code == 201
    return source, dest, response.json()["transaction"]["id"]


def test_entries_are_paged_in_sequence_order(client):
    source = make_wallet(client, "Asha", amount=50000)
    dest = make_wallet(client, "Ravi")
    for _ in range(4):
        assert transfer(client, source, dest, 100).status_code == 201

    seen, after_id = [], None
    for _ in range(10):  # bounded, so broken paging cannot loop forever
        params = {"limit": 2} | ({"after_id": after_id} if after_id is not None else {})
        page = client.get(f"/wallets/{source}/entries", params=params)
        assert page.status_code == 200
        assert len(page.json()["entries"]) <= 2
        seen += page.json()["entries"]
        after_id = page.json()["next_after_id"]
        if after_id is None:
            break
    assert after_id is None
    assert len(seen) == 5  # one deposit and four transfers
    assert [e["seq"] for e in seen] == sorted({e["seq"] for e in seen})


def test_transaction_read_shows_entries(client):
    _, _, transaction_id = posted_transfer(client)
    response = client.get(f"/transactions/{transaction_id}")
    assert response.status_code == 200
    assert response.json()["id"] == transaction_id
    assert len(response.json()["entries"]) == 2
    assert response.json()["reversed_by"] is None


def test_admin_reversal_mirrors_the_original(client, admin):
    source, dest, transaction_id = posted_transfer(client)
    response = reverse(client, transaction_id, admin["headers"])
    assert response.status_code == 201
    reversal = response.json()["transaction"]
    assert (reversal["type"], reversal["reverses_id"]) == ("REVERSAL", transaction_id)
    assert (reversal["admin_id"], reversal["reason"]) == (admin["id"], "entered twice")
    assert (balance(client, source), balance(client, dest)) == (50000, 0)
    assert client.get(f"/transactions/{transaction_id}").json()["reversed_by"] == reversal["id"]


def test_second_reversal_is_409(client, admin):
    _, _, transaction_id = posted_transfer(client)
    assert reverse(client, transaction_id, admin["headers"]).status_code == 201
    again = reverse(client, transaction_id, admin["headers"])
    assert (again.status_code, error_code(again)) == (409, "ALREADY_REVERSED")
