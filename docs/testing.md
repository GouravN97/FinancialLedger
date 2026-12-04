# Testing: plan, test cases, results and skill evaluations

Financial Ledger & Wallet API, release 1.0 (FR-1 to FR-5). Last updated 2026-12-04 by Gourav Nayak (API owner), with Claude.

Related records: [defects.md](defects.md) (defect log, TQ-8), [testing/performance.md](testing/performance.md) (TQ-11), [testing/inspection.md](testing/inspection.md) (TQ-13), [traceability.md](traceability.md).

## 1. Approach

Every requirement is tested at the lowest level that can prove it, and the functional requirements are tested again end to end through HTTP. Tests are automated with pytest, run on every push and pull request in CI, and need no network and no external service.

| Level | What it proves | Where | Requirement |
|---|---|---|---|
| Unit | Money parsing and formatting, canonical JSON, hash chain, request fingerprint, ledger balance arithmetic | `tests/test_money_and_hashing.py`, `tests/test_ledger_service.py` | TQ-1, TQ-6 |
| Integration (service + real SQLite file) | Schema constraints and triggers, one database transaction per operation, rollback when any step fails, race safety, reconciliation, admin keys | `tests/test_schema.py`, `tests/test_concurrency_and_rollback.py`, `tests/test_reconciliation.py`, `tests/test_admin_keys.py` | TQ-2, TQ-4, TQ-10 |
| System (HTTP, end to end) | Each of FR-1 to FR-5 through the real FastAPI app | `tests/e2e/test_fr1_wallets.py` to `test_fr5_reconciliation.py` | TQ-3 |
| Negative | Insufficient funds, negative and fractional amounts, invalid and reused idempotency keys, malformed IDs, 20 concurrent transfers | Spread across the files above; listed in section 4 | TQ-4 |
| Security | Admin authentication and its order, input validation of every parameter, no leaked internals, keys never stored or returned | `tests/e2e/test_security.py`, `tests/e2e/test_api_extras.py` | TQ-9, NFR-9 to NFR-13 |
| Durability | A committed transfer survives killing the process, and a half-finished one leaves nothing | `tests/test_durability.py`, `tests/test_crash_http.py` | TQ-12, NFR-5, NFR-6 |
| Documentation | Every endpoint has request and response examples that match real responses; no SQL outside the repository | `tests/e2e/test_openapi_docs.py`, `tests/test_admin_keys.py` | NFR-16, NFR-21 |
| Performance | p95 latency, concurrent throughput, reconciliation time | `tests/test_performance.py` (marker `perf`) | TQ-11, NFR-1 to NFR-4 |
| Tooling | The CI check scripts and the skills' scripts | `tests/test_ci_checks.py`, `tests/test_local_check_skill.py`, `tests/test_simulate_transfer_skill.py` | SK-1, SK-5, SK-6, SK-8 |

### Isolation, fixtures and stand-ins (TQ-5)

- **New database for every test.** `tests/conftest.py` and `tests/e2e/conftest.py` create a fresh SQLite file in pytest's `tmp_path` and run the migrations. The e2e fixture also sets `LEDGER_DB_PATH` to that file, so a test can never touch a developer's database (NFR-7). Concurrency tests need a file rather than `:memory:`, because each connection to `:memory:` gets its own separate database.
- **HTTP without a network.** The e2e tests drive the app in-process with FastAPI's `TestClient`. The crash test is the exception: it starts a real Uvicorn process on a free port of 127.0.0.1 so that it can kill it.
- **Fault injection.** `test_failure_at_any_step_rolls_everything_back` uses `monkeypatch` to make each write step fail in turn, then checks that nothing was written.
- **Stand-in servers.** The skill tests run the skill scripts against a small server built on `LedgerService`, including deliberately broken variants: no race safety, a crashing server, a server that answers 503. This tests the skill without depending on the API. Case 5 of each skill then runs against the real server.
- **Admin keys** are generated per test and only their hash is stored (`tests/support/api.py`).

## 2. How to run

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install pytest pytest-cov ruff fastapi uvicorn httpx
ruff check .
python -m pytest -q -rs                                # 207 tests; -rs lists anything skipped
python -m pytest -m perf -s                            # the 4 performance tests
python scripts/check_skills.py && python scripts/check_brain.py
python skills/local-check/scripts/local_check.py       # SK-5
```

The performance tests are left out of the default run (`addopts = "-m 'not perf'"` in `pyproject.toml`) because they take longer and their limits depend on the machine.

## 3. Continuous integration

`.github/workflows/ci.yml` runs on every push and every pull request, on `ubuntu-latest` with Python 3.11:

| Step | Command | Fails the build when |
|---|---|---|
| Lint | `ruff check .` | Any lint error (NFR-19) |
| Tests and coverage | `python -m pytest -q -rs --cov=app/ledger --cov-fail-under=85` | Any test fails, or ledger coverage is below 85% (NFR-18) |
| Skill and brain checks | `python scripts/check_skills.py && python scripts/check_brain.py` | A `SKILL.md` has bad front matter, or a brain note has a broken link or no front matter (SK-1) |
| local-check | `python skills/local-check/scripts/local_check.py --skip-install --skip-tests` | The real server does not start or `/health` is not 200 (NFR-20) |
| Secret scan | `gitleaks/gitleaks-action@v2` | A secret is committed (NFR-15) |

Team rule: a pull request into `main` needs one approving review and a passing CI run before it is merged.

## 4. Test cases

The functional requirements (system tests through HTTP, plus the service and integration tests that cover each one in detail):

| FR | Case | Expected | Test |
|---|---|---|---|
| FR-1 | Create account, wallet, deposit, read balance | 201s; the deposit has one DEBIT and one CREDIT entry; balance equals the deposit | `e2e/test_fr1_wallets.py::test_create_account_wallet_deposit_and_read_balance` |
| FR-1 | Second wallet in the same currency | 409 `WALLET_EXISTS` | `e2e/test_fr1_wallets.py::test_second_wallet_in_the_same_currency_is_409` |
| FR-1 | Unknown wallet; malformed wallet id | 404 `WALLET_NOT_FOUND`; 400 `VALIDATION_ERROR` | `e2e/test_fr1_wallets.py::test_unknown_wallet_is_404_and_bad_id_is_400` |
| FR-1 | One SYSTEM and one FX_CLEARING wallet per currency, seeded once | Exactly one of each | `test_schema.py::test_one_system_and_one_fx_wallet_per_currency`, `test_seeding_twice_creates_no_duplicates` |
| FR-2 | Transfer | 201 with two entries and both balances | `e2e/test_fr2_transfers.py::test_transfer_is_201_with_entries_and_balances` |
| FR-2 | Retry with the same key and body | Same body, `Idempotent-Replayed: true`, balances unchanged | `e2e/test_fr2_transfers.py::test_retry_with_the_same_key_is_replayed` |
| FR-2 | Same key, different body | 409 `IDEMPOTENCY_KEY_REUSED`, nothing moved | `e2e/test_fr2_transfers.py::test_same_key_with_a_different_body_is_409` |
| FR-2 | No `Idempotency-Key` | 400 `IDEMPOTENCY_KEY_REQUIRED` | `e2e/test_fr2_transfers.py::test_missing_key_is_400` |
| FR-2 | Insufficient funds, then retry | 422 `INSUFFICIENT_FUNDS`; the retry gets the same 422 with `Idempotent-Replayed: true`; nothing moved | `e2e/test_fr2_transfers.py::test_insufficient_funds_is_422_and_stored_with_the_key` |
| FR-3 | 20 parallel transfers from a wallet that can afford 5 | Exactly 5 succeed; balance never negative | `e2e/test_fr3_concurrency.py::test_exactly_the_affordable_number_of_20_parallel_transfers_succeed`, `test_concurrency_and_rollback.py::test_twenty_simultaneous_transfers_never_overspend` |
| FR-3 | Lock held longer than the busy timeout | 503 `SERVICE_BUSY`, nothing written | `test_concurrency_and_rollback.py::test_lock_timeout_gives_service_busy_and_writes_nothing` |
| FR-3 | Failure at each step of a transfer | Full rollback | `test_concurrency_and_rollback.py::test_failure_at_any_step_rolls_everything_back` |
| FR-4 | History paging in sequence order | Pages of at most `limit`; all 5 entries seen once, in sequence order; last page has `next_after_id: null` | `e2e/test_fr4_history.py::test_entries_are_paged_in_sequence_order` |
| FR-4 | Read a transaction | Entries and `reversed_by` | `e2e/test_fr4_history.py::test_transaction_read_shows_entries` |
| FR-4 | Admin reversal | 201 `REVERSAL` linked to the original, with the admin and reason; balances back to before the transfer | `e2e/test_fr4_history.py::test_admin_reversal_mirrors_the_original` |
| FR-4 | Reverse twice | 409 `ALREADY_REVERSED` | `e2e/test_fr4_history.py::test_second_reversal_is_409` |
| FR-4 | `UPDATE` or `DELETE` on ledger tables | Rejected by triggers | `test_schema.py::test_ledger_entries_cannot_be_updated_or_deleted`, `test_transactions_cannot_be_updated_or_deleted`, `test_idempotency_keys_cannot_be_updated_or_deleted` |
| FR-5 | Reconciliation after activity | 200, `PASS`, all seven checks pass | `e2e/test_fr5_reconciliation.py::test_reconciliation_passes_after_activity` |
| FR-5 | Reconciliation without an admin key | 401 `UNAUTHORIZED` | `e2e/test_fr5_reconciliation.py::test_reconciliation_without_the_admin_key_is_401` |
| FR-5 | Tampered amount, balanced tamper, wrong stored balance, deleted transaction | `FAIL`, naming the broken check | `test_reconciliation.py` (TQ-10) |

Negative and security cases (TQ-4, TQ-9):

| Case | Expected | Test |
|---|---|---|
| Amount `0`, `-1`, `100000001`, `100.0`, `1.5`, `"100"`, `true`, `null` on deposits and transfers | 400 `VALIDATION_ERROR`, nothing moved | `e2e/test_security.py::test_out_of_range_value_is_400` (16 cases) |
| Unknown JSON field on each of the five POST endpoints | 400 `VALIDATION_ERROR` | `e2e/test_security.py::test_unknown_json_field_is_400` |
| Bad `limit` or `after_id` | 400 `VALIDATION_ERROR` | `e2e/test_security.py::test_bad_paging_parameter_is_400` |
| Malformed `Idempotency-Key` | 400 `VALIDATION_ERROR` | `e2e/test_security.py::test_malformed_idempotency_key_is_400` |
| Missing, wrong or revoked admin key | 401 `UNAUTHORIZED` | `e2e/test_security.py::test_admin_endpoint_rejects_bad_credentials` |
| Bad admin key with a known idempotency key | 401, the stored response is not returned | `e2e/test_security.py::test_authentication_comes_before_the_idempotency_lookup` |
| Admin key in any response, log or stored record | Never present | `e2e/test_security.py::test_admin_key_never_appears_in_responses_or_stored_records` |
| Client errors and an unexpected exception | Error format only; no stack trace, SQL or path | `e2e/test_security.py::test_client_error_leaks_nothing`, `test_unexpected_failure_leaks_nothing` |
| Floats rejected at every layer | `parse_amount` refuses floats; `CHECK (typeof = 'integer')` refuses REAL | `test_money_and_hashing.py::test_parse_amount_rejects_anything_but_int`, `test_schema.py::test_fractional_amount_rejected` (TQ-6) |
| User wallet below zero, written directly in SQL | Rejected by a CHECK constraint | `test_schema.py::test_user_wallet_cannot_go_negative` |

## 5. Execution results

| Date | Where | Code | Result |
|---|---|---|---|
| 2026-12-04 | Gourav's laptop: Ubuntu, Python 3.12, all dependencies | `main` plus the PR #7 changes | **206 passed**, 0 skipped, 4 deselected (performance), 1 warning (an httpx deprecation notice from Starlette) |
| 2026-12-04 | Gourav's laptop | `main` after PR #7 | local-check: install, build, tests, server, health all PASS |
| 2026-12-04 | Cloud VM: Linux, 2 CPU cores, Python 3.13.18, SQLite 3.53.1, no FastAPI | Stage 3 branch | All 128 tests that do not need FastAPI passed; ruff, the skill check and the brain check passed |
| 2026-12-04 | Same VM | Stage 3 branch | Performance: NFR-1 p95 transfer 0.82 ms (limit 100 ms); NFR-2 p95 get wallet 0.017 ms (50 ms); NFR-3 20 simultaneous transfers 0.55 s (10 s); NFR-4 reconcile 11,020 transactions 0.22 s, PASS (5 s) |

The Stage 3 branch adds one test (`test_skills_in_a_group_folder_are_checked`, PR #10), so a full run on `main` after this PR is **207 tests**. CI runs on every pull request; see the Actions tab of the repository for each run.

Earlier performance results and their limits are in [testing/performance.md](testing/performance.md): the numbers are for the service layer, on 2 cores rather than the SRS's 4-core machine.

## 6. Skill evaluation results (TQ-7)

Each skill has its cases in `evals/evals.md` next to its `SKILL.md`. Detailed run records sit in the same folder.

| Skill | Cases | Latest result | Record |
|---|---|---|---|
| simulate-transfer | 1–5 | All pass. Cases 1–4 run automatically against stand-in servers (healthy, broken race safety, wrong admin key, no server); case 5 passed against the real server on 2026-11-29, with final balances 10000 / 40000 | `skills/simulate-transfer/evals/evals.md`, `tests/test_simulate_transfer_skill.py` |
| local-check | 1–5 | All pass. Case 1 on the real server on 2026-12-04; cases 2–4 automatic against stand-in servers; case 5 on 2026-11-28 with a stand-in API | `skills/local-check/evals/evals.md`, `tests/test_local_check_skill.py` |
| brain-ingest | 1–5 | All pass (2026-12-04, real agent run on a throwaway copy) | `skills/brain/brain-ingest/evals/2026-12-04-run.md` |
| brain-refine | 1–5 | All pass. Cases 1 and 5 on the repository, 2–4 on a throwaway copy; the case 3 run found defect D-5 | `skills/brain/brain-refine/evals/2026-12-04-run.md` |
| brain-query | 1–5 | All pass, with full cited answers recorded | `skills/brain/brain-query/evals/2026-12-04-run.md` |

The agent-run evals (the three brain skills) were run in the same session that prepared some of their inputs. Each record says so, and they are to be re-run in a fresh session before Stage 4.

## 7. Defects

Six defects are logged in [defects.md](defects.md), each with its fix and a regression test: D-1 broken brain links, D-2 an SRS gap in the hashed fields, D-3 SQL outside the repository, D-4 missing OpenAPI response examples, D-5 a brain-refine log row that broke a link, and D-6 a skill checker that missed `skills/brain/`.

## 8. Known gaps and risks

- **NFR-1 and NFR-2 are measured at the service layer only.** They are stated for HTTP requests, so they still need a run through the API on the SRS's 4-core machine.
- **Inspection rows** NFR-10, NFR-14, NFR-16, NFR-17 and NFR-21 in `testing/inspection.md` need re-checking now that the API is merged. The Quality owner should do this, not the author of the code.
- **GitHub issues** have not been filed for the defects yet.
- **SQLite version.** The SQLite WAL documentation reports a rare WAL-reset data race in versions 3.7.0 to 3.51.2, fixed in 3.51.3, with backports in 3.44.6 and 3.50.7 ([[sqlite-wal-mode]] in the brain). Each team machine should check `python -c "import sqlite3; print(sqlite3.sqlite_version)"`. Our writers are serialised by `BEGIN IMMEDIATE`, but checkpoints can still overlap.
