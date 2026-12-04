# Inspection checklist (TQ-13)

State of the repository on branch `quality/inspection`, before the FastAPI API is merged. "Pending" means the thing to inspect does not exist yet; it is **not** a pass.

**Review status:** inspected by Claude (AI) for Shive S Bhat. Shive has not yet reviewed these results.

| NFR | What was checked | By whom | Result | Date |
|---|---|---|---|---|
| NFR-5 (power loss) | `app/db/connection.py` sets `journal_mode=WAL`, `synchronous=FULL` and `fullfsync=ON` (effective on macOS) on every connection made by `connect()`; money operations commit before returning (`LedgerService._keyed`). Power loss itself was not simulated. | Claude (AI) | Pass (by code reading) | 2026-11-28 |
| NFR-10 | Searched tracked files for hard-coded keys: the only match is a made-up test value in `tests/test_simulate_transfer_skill.py`. The service stores a response body and a request fingerprint, not headers. Server logs and API responses cannot be inspected yet. | Claude (AI) | Pending: repository and ledger core pass; logs and responses wait for the API | 2026-11-28 |
| NFR-12 | All SQL in `app/ledger/repository.py` and `app/db/connection.py` binds values with `?`. The f-strings build only savepoint names (the constant `op`) and an `int()`-converted PRAGMA value. API code not yet present. | Claude (AI) | Pass for the ledger core; re-check after the API PR | 2026-11-28 |
| NFR-14 | Default listen address of the server. No server or start command exists yet. | Claude (AI) | Pending | 2026-11-28 |
| NFR-16 | Searched `app/` for SQL: only `repository.py` and `connection.py` issue it. Money rules are in `service.py`, `reconciliation.py` and the helpers they call (`money.py`). `skills/local-check` inserts a throwaway admin key by SQL; it is a check script, not product code. | Claude (AI) | Pass for the ledger core; re-check that routes contain no SQL | 2026-11-28 |
| NFR-17 | Access control as one replaceable FastAPI dependency. No routes exist yet. | Claude (AI) | Pending | 2026-11-28 |
| NFR-21 | Every endpoint in the OpenAPI document with an example request and response. No OpenAPI document exists yet. | Claude (AI) | Pending | 2026-11-28 |
