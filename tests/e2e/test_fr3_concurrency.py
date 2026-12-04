"""FR-3 through HTTP: parallel transfers never overspend (TQ-3, TQ-4)."""

import threading

from tests.support.http import balance, error_code, make_wallet, transfer

PARALLEL = 20


def test_exactly_the_affordable_number_of_20_parallel_transfers_succeed(client):
    source = make_wallet(client, "Asha", amount=50000)
    dest = make_wallet(client, "Ravi")
    barrier = threading.Barrier(PARALLEL)
    results = [None] * PARALLEL

    def worker(i):
        barrier.wait()
        results[i] = transfer(client, source, dest, 10000)

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(PARALLEL)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=60)

    assert all(r is not None for r in results), "a request did not finish"
    succeeded = [r for r in results if r.status_code == 201]
    rejected = [r for r in results if r.status_code != 201]
    assert len(succeeded) == 5
    assert len(rejected) == 15
    assert {(r.status_code, error_code(r)) for r in rejected} == {(422, "INSUFFICIENT_FUNDS")}
    assert (balance(client, source), balance(client, dest)) == (0, 50000)
