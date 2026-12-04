"""Performance tests for NFR-1 to NFR-4 (TQ-11).

Run them before each stage, not on every push (they take about a minute):

    python -m pytest -m perf -s

Precondition from SRS v1.1 Section 5.1: 10,000 transactions already stored.

These measure the ledger core (LedgerService) directly. The HTTP layer adds
JSON parsing and routing on top, so once the FastAPI routes exist the API
owner should repeat NFR-1 and NFR-2 through HTTP; the ledger's share of the
100 ms / 50 ms budget is what these tests pin down.
"""

import statistics
import threading
import time

import pytest

from app.db.connection import connect, init_db
from app.errors import LedgerError
from app.ledger.reconciliation import reconcile
from app.ledger.service import LedgerService
from tests.conftest import idem

pytestmark = pytest.mark.perf

STORED_TRANSACTIONS = 10_000
SAMPLES = 1_000


def p95(values):
    return statistics.quantiles(values, n=100)[94]


@pytest.fixture(scope="module")
def big_db(tmp_path_factory):
    """A ledger holding 10,000 transactions across 20 wallets."""
    path = tmp_path_factory.mktemp("perf") / "perf.db"
    init_db(path).close()
    conn = connect(path)
    conn.execute("PRAGMA synchronous = OFF")  # seeding only; every measurement uses a normal connection
    svc = LedgerService(conn)
    wallets = [svc.create_wallet(svc.create_account(f"user{i}")["id"], "INR")["id"] for i in range(20)]
    for w in wallets:
        svc.deposit(w, 50_000_000, idem({"seed": w}, f"/wallets/{w}/deposits"))
    made = len(wallets)
    i = 0
    while made < STORED_TRANSACTIONS:
        src, dst = wallets[i % 20], wallets[(i + 7) % 20]
        body = {"source_wallet_id": src, "destination_wallet_id": dst, "amount_minor": 100 + i % 50}
        assert svc.transfer(src, dst, body["amount_minor"], idem(body)).status == 201
        made += 1
        i += 1
    conn.close()
    return path, wallets


def test_nfr1_transfer_p95_under_100ms(big_db):
    path, wallets = big_db
    conn = connect(path)  # normal settings: WAL + synchronous=FULL
    svc = LedgerService(conn)
    times = []
    for i in range(SAMPLES):
        src, dst = wallets[i % 20], wallets[(i + 3) % 20]
        body = {"source_wallet_id": src, "destination_wallet_id": dst, "amount_minor": 1}
        start = time.perf_counter()
        out = svc.transfer(src, dst, 1, idem(body))
        times.append((time.perf_counter() - start) * 1000)
        assert out.status == 201
    conn.close()
    result = p95(times)
    print(f"\nNFR-1 transfer: p95 {result:.2f} ms, median {statistics.median(times):.2f} ms over {SAMPLES}")
    assert result <= 100


def test_nfr2_get_wallet_p95_under_50ms(big_db):
    path, wallets = big_db
    conn = connect(path)
    svc = LedgerService(conn)
    times = []
    for i in range(SAMPLES):
        start = time.perf_counter()
        svc.get_wallet(wallets[i % 20])
        times.append((time.perf_counter() - start) * 1000)
    conn.close()
    result = p95(times)
    print(f"\nNFR-2 get wallet: p95 {result:.3f} ms over {SAMPLES}")
    assert result <= 50


def test_nfr3_twenty_simultaneous_transfers_within_10s(big_db):
    path, wallets = big_db
    source, dest = wallets[0], wallets[1]
    statuses, barrier = [], threading.Barrier(20)

    def worker():
        conn = connect(path)
        try:
            svc = LedgerService(conn)
            body = {"source_wallet_id": source, "destination_wallet_id": dest, "amount_minor": 5}
            barrier.wait()
            try:
                statuses.append(svc.transfer(source, dest, 5, idem(body)).status)
            except LedgerError as err:
                statuses.append(err.code)
        finally:
            conn.close()

    threads = [threading.Thread(target=worker) for _ in range(20)]
    start = time.perf_counter()
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=30)
    elapsed = time.perf_counter() - start
    print(f"\nNFR-3 20 simultaneous transfers: {elapsed:.2f} s, statuses {sorted(map(str, statuses))[:3]}...")
    assert len(statuses) == 20 and "SERVICE_BUSY" not in statuses
    assert elapsed <= 10


def test_nfr4_reconcile_10000_transactions_within_5s(big_db):
    path, _ = big_db
    conn = connect(path)
    start = time.perf_counter()
    report = reconcile(conn)
    elapsed = time.perf_counter() - start
    conn.close()
    print(f"\nNFR-4 reconcile {report['transactions_checked']} transactions: {elapsed:.2f} s, {report['status']}")
    assert report["status"] == "PASS"
    assert report["transactions_checked"] >= STORED_TRANSACTIONS
    assert elapsed <= 5
