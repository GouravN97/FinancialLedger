# ADR 0004: Concurrency control with BEGIN IMMEDIATE

- Status: Accepted
- Date: 2026-12-04 (records the design implemented in PR #2 and PR #6)
- Author: Gourav Nayak (API owner)
- Requirements: FR-3.1 to FR-3.5, FR-5.1, NFR-5, NFR-6

## Context
Two transfers from the same wallet can arrive at the same moment. If both read the balance before either writes, both can pass the "enough funds" check and the wallet goes negative: the lost-update race. SQLite allows only one writer at a time, but a plain `BEGIN` takes the write lock only at the first write, after the balance has been read. Research: [[sqlite-transactions-and-locking]].

## Decision
1. Every write (accounts, wallets, deposits, transfers, reversals) starts with `BEGIN IMMEDIATE`, which takes the write lock before the first read. The balance check, entries, new balances, hash chain and idempotency record all happen inside that one transaction (FR-3.1).
2. Connections are opened with `isolation_level=None` (`app/db/connection.py`), so Python's `sqlite3` module never opens transactions on its own and the service controls them.
3. `PRAGMA busy_timeout = 5000`: a request waits up to 5 seconds for the lock. If it still cannot get it, the service raises `503 SERVICE_BUSY`, nothing is written, and the client retries with the same `Idempotency-Key` (FR-3.3, ADR 0003).
4. `PRAGMA journal_mode = WAL`, so reads (wallet, history, reconciliation) are not blocked by a writer; reconciliation reads one consistent snapshot in a deferred transaction (FR-5.1).
5. `PRAGMA synchronous = FULL`, so a committed transaction survives a crash or power loss (NFR-5, NFR-6).
6. The API opens one connection per request and runs the service call in a worker thread (`with_service` in `app/api.py`), so requests do not share a connection or its transaction state.

## Consequences
- No balance can go negative under parallel load. `tests/test_concurrency_and_rollback.py` runs 20 simultaneous transfers and checks that exactly the affordable number succeed; `tests/e2e/test_fr3_concurrency.py` does the same through HTTP.
- Writes are fully serialised, so throughput is limited to one write at a time. The NFR-1 to NFR-4 performance tests measure this; at our scale it is well within the targets.
- The database must be a file on a local disk. WAL does not work reliably on network file systems, and `:memory:` gives each connection its own database.

## Alternatives considered
- **Plain `BEGIN` (deferred)**: rejected, it allows the lost-update race described above.
- **Optimistic locking (version column, retry on conflict)**: more code and retry logic in every write path, for no benefit when SQLite already has a single writer.
- **`UPDATE ... SET balance = balance - ? WHERE balance >= ?`**: protects the balance but not the rest of the posting (entries, hash chain, idempotency record), which must change together.
- **A different database (PostgreSQL with row locks)**: allows parallel writes to different wallets, but the course specifies SQLite.
