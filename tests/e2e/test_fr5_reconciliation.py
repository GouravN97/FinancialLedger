"""FR-5 through HTTP: reconciliation (TQ-3)."""

from tests.support.http import error_code, keyed, make_wallet, transfer


def test_reconciliation_passes_after_activity(client, admin):
    source = make_wallet(client, "Asha", amount=50000)
    dest = make_wallet(client, "Ravi")
    sent = transfer(client, source, dest, 10000)
    assert sent.status_code == 201
    reversal = client.post(f"/transactions/{sent.json()['transaction']['id']}/reversal",
                           json={"reason": "test"}, headers={**admin["headers"], **keyed()})
    assert reversal.status_code == 201

    report = client.get("/admin/reconciliation", headers=admin["headers"])
    assert report.status_code == 200
    assert report.json()["status"] == "PASS"
    assert report.json()["transactions_checked"] == 3


def test_reconciliation_without_the_admin_key_is_401(client):
    response = client.get("/admin/reconciliation")
    assert (response.status_code, error_code(response)) == (401, "UNAUTHORIZED")
