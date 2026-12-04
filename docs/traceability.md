# Traceability matrix (SRS v1.1)

One row per requirement. ADR numbers refer to `docs/adr/`. "—" means none applies or none exists yet; the last column says what is open. PR numbers are the GitHub pull requests that merged the work into `main`. Test results are in [testing.md](testing.md) and defects in [defects.md](defects.md). **Issue numbers have not been recorded**: add them once the GitHub issues are filed. FR-6 (Low priority) is not implemented and is not listed.

| Requirement | Issue | PR | Test | Skill | ADR | Notes |
|---|---|---|---|---|---|---|
| FR-1.1 | Not recorded | #2, #5 | `tests/test_ledger_service.py`, `tests/e2e/test_fr1_wallets.py` | — | 0002 | |
| FR-1.2 | Not recorded | #2, #5 | `tests/test_ledger_service.py`, `tests/test_schema.py`, `tests/e2e/test_fr1_wallets.py` | simulate-transfer | 0002 | |
| FR-1.3 | Not recorded | #2 | `tests/test_schema.py` | — | 0002 |  |
| FR-1.4 | Not recorded | #2, #5 | `tests/test_ledger_service.py`, `tests/e2e/test_fr1_wallets.py` | simulate-transfer | 0001 | |
| FR-1.5 | Not recorded | #2, #5 | `tests/test_ledger_service.py`, `tests/test_reconciliation.py`, `tests/e2e/test_fr1_wallets.py` | simulate-transfer | 0002 | |
| FR-1.6 | Not recorded | #2, #5 | `tests/test_ledger_service.py`, `tests/e2e/test_fr1_wallets.py` | — | — | |
| FR-2.1 | Not recorded | #2, #5 | `tests/test_ledger_service.py`, `tests/e2e/test_fr2_transfers.py`, `tests/e2e/test_security.py` | — | 0003 | |
| FR-2.2 | Not recorded | #2, #5 | `tests/test_money_and_hashing.py`, `tests/e2e/test_fr2_transfers.py` | — | 0003 | |
| FR-2.3 | Not recorded | #2, #5 | `tests/test_ledger_service.py`, `tests/e2e/test_fr2_transfers.py` | simulate-transfer | 0002, 0003 | |
| FR-2.4 | Not recorded | #2, #5 | `tests/test_ledger_service.py`, `tests/e2e/test_fr2_transfers.py` | simulate-transfer | 0003 | |
| FR-2.5 | Not recorded | #2, #5 | `tests/test_ledger_service.py`, `tests/e2e/test_fr2_transfers.py` | — | 0003 | |
| FR-2.6 | Not recorded | #2 | `tests/test_ledger_service.py`, `tests/test_concurrency_and_rollback.py` | — | 0003 |  |
| FR-2.7 | Not recorded | #2, #5 | `tests/test_money_and_hashing.py`, `tests/test_ledger_service.py`, `tests/e2e/test_security.py` | — | 0001, 0005 | |
| FR-2.8 | Not recorded | #2, #5 | `tests/test_ledger_service.py`, `tests/e2e/test_fr2_transfers.py` | simulate-transfer | — | |
| FR-2.9 | Not recorded | #2, #5 | `tests/test_ledger_service.py`, `tests/e2e/test_fr2_transfers.py` | simulate-transfer | 0002 | |
| FR-2.10 | Not recorded | #2 | `tests/test_ledger_service.py` | — | — |  |
| FR-3.1 | Not recorded | #2 | `tests/test_concurrency_and_rollback.py` | simulate-transfer | 0002, 0004 |  |
| FR-3.2 | Not recorded | #2 | `tests/test_concurrency_and_rollback.py` | — | 0002, 0004 |  |
| FR-3.3 | Not recorded | #2 | `tests/test_concurrency_and_rollback.py` | — | 0002, 0004 |  |
| FR-3.4 | Not recorded | #2, #5 | `tests/test_concurrency_and_rollback.py`, `tests/e2e/test_fr3_concurrency.py` | simulate-transfer | 0002, 0004 | |
| FR-3.5 | Not recorded | #2 | `tests/test_schema.py` | — | 0002 |  |
| FR-4.1 | Not recorded | #2 | `tests/test_schema.py` | — | 0002 |  |
| FR-4.2 | Not recorded | #2, #5 | `tests/test_ledger_service.py`, `tests/test_schema.py`, `tests/e2e/test_fr4_history.py` | — | 0002 | Reversal over HTTP |
| FR-4.3 | Not recorded | #2, #5 | `tests/test_ledger_service.py`, `tests/test_schema.py`, `tests/e2e/test_fr4_history.py` | — | 0002 | |
| FR-4.4 | Not recorded | #2 | `tests/test_ledger_service.py`, `tests/test_money_and_hashing.py`, `tests/test_reconciliation.py` | — | 0002 |  |
| FR-4.5 | Not recorded | #2 | `tests/test_money_and_hashing.py` | — | 0002 |  |
| FR-4.6 | Not recorded | #2, #5 | `tests/test_ledger_service.py`, `tests/e2e/test_fr4_history.py` | — | — | |
| FR-4.7 | Not recorded | #2, #5 | `tests/test_ledger_service.py`, `tests/e2e/test_fr4_history.py` | — | — | |
| FR-5.1 | Not recorded | #2, #5 | `tests/test_reconciliation.py`, `tests/e2e/test_fr5_reconciliation.py`, `tests/e2e/test_security.py` | simulate-transfer | 0002 | |
| FR-5.2 | Not recorded | #2 | `tests/test_reconciliation.py` | simulate-transfer | 0002 |  |
| FR-5.3 | Not recorded | #2 | `tests/test_reconciliation.py` | — | 0002 |  |
| FR-5.4 | Not recorded | #2 | `tests/test_reconciliation.py` | — | 0002 |  |
| NFR-1 | Not recorded | #3 | `tests/test_performance.py` | — | — | Service level; see testing/performance.md |
| NFR-2 | Not recorded | #3 | `tests/test_performance.py` | — | — | Service level |
| NFR-3 | Not recorded | #3 | `tests/test_performance.py` | — | — | Service level |
| NFR-4 | Not recorded | #3 | `tests/test_performance.py` | — | 0002 | Service level |
| NFR-5 | Not recorded | #2, #5 | `tests/test_durability.py`, `tests/test_crash_http.py` | — | — | Power loss: inspection |
| NFR-6 | Not recorded | #2 | `tests/test_durability.py`, `tests/test_concurrency_and_rollback.py` | — | 0002 |  |
| NFR-7 | Not recorded | #2 | `tests/conftest.py` | — | — |  |
| NFR-8 | Not recorded | #2 | `tests/test_money_and_hashing.py`, `tests/test_schema.py` | — | 0001 |  |
| NFR-9 | Not recorded | #5 | `tests/e2e/test_security.py` | — | 0003, 0005 | |
| NFR-9a | Not recorded | #6, #7 | `tests/e2e/test_api_extras.py::test_admin_key_tool_create_list_revoke`, `tests/test_admin_keys.py` | — | 0005 |  |
| NFR-10 | Not recorded | #5, #7 | `tests/e2e/test_security.py`, `tests/test_admin_keys.py`, `tests/test_simulate_transfer_skill.py` | simulate-transfer, local-check | — | Server logs: inspection row to re-check |
| NFR-11 | Not recorded | #5 | `tests/e2e/test_security.py` | — | 0005 | |
| NFR-12 | Not recorded | #2, #7 | `tests/test_admin_keys.py::test_no_sql_outside_the_repository_and_connection_modules` | — | — | All SQL now in the repository; inspection row to re-check |
| NFR-13 | Not recorded | #5 | `tests/e2e/test_security.py` | — | 0005 | |
| NFR-14 | Not recorded | #6 | — | — | — | `python -m app` listens on 127.0.0.1 by default; inspection row to re-check |
| NFR-15 | Not recorded | #4 | — | — | — | gitleaks step in ci.yml, runs on every pull request |
| NFR-16 | Not recorded | #7 | `tests/test_admin_keys.py::test_no_sql_outside_the_repository_and_connection_modules` | — | 0002, 0005 | All SQL in the repository; inspection row to re-check |
| NFR-17 | Not recorded | #6 | `tests/e2e/test_security.py::test_authentication_comes_before_the_idempotency_lookup` | — | 0005 | `require_admin` is the one dependency; inspection row to re-check |
| NFR-18 | Not recorded | #4 | — | — | — | Coverage gate (85% of `app/ledger`) in ci.yml, runs on every pull request |
| NFR-19 | Not recorded | #4 | — | — | — | ruff in ci.yml, runs on every pull request |
| NFR-20 | Not recorded | #5 | `tests/test_local_check_skill.py` | local-check | — | Passed on Gourav's laptop (2026-12-04) and runs in CI; other two laptops to do |
| NFR-21 | Not recorded | #7 | `tests/e2e/test_openapi_docs.py` | — | 0005 | Inspection row to re-check |
| SK-1 | Not recorded | #4; skills/brain/ group folder in the Stage 2 PR | `tests/test_ci_checks.py` | — | — |  |
| SK-2 | Not recorded | #2, #8, Stage 3 PR | — | brain-ingest | — | Eval cases 1–5 passed (2026-12-04) |
| SK-3 | Not recorded | #5, #8, Stage 3 PR | — | brain-refine | — | Eval cases 1–5 passed (2026-12-04); case 3 found D-5 |
| SK-4 | Not recorded | #6 | — | brain-query | — | Cases 1–5 passed, see `skills/brain/brain-query/evals/2026-12-04-run.md` |
| SK-5 | Not recorded | #5 | `tests/test_local_check_skill.py` | local-check | — | Case 1 passed on the real server (2026-12-04) |
| SK-6 | Not recorded | #2, #6 | `tests/test_simulate_transfer_skill.py` | simulate-transfer | — | Case 5 passed on the real server (2026-11-29) |
| SK-7 | Not recorded | #5, #6 | — | brain-ingest, brain-refine, brain-query, local-check, simulate-transfer | — |  |
| SK-8 | Not recorded | #5, #8, #10, Stage 3 PR | — | brain-ingest, brain-refine, brain-query, local-check, simulate-transfer | — | Run records in each skill's `evals/` folder |
| TQ-1 | Not recorded | #2 | `tests/test_money_and_hashing.py`, `tests/test_ledger_service.py` | — | — |  |
| TQ-2 | Not recorded | #2 | `tests/test_concurrency_and_rollback.py` | — | — |  |
| TQ-3 | Not recorded | #5 | `tests/e2e/test_fr1_wallets.py` to `tests/e2e/test_fr5_reconciliation.py` | — | — | FR-6 not in release 1.0 |
| TQ-4 | Not recorded | #2 | `tests/test_ledger_service.py`, `tests/test_concurrency_and_rollback.py`, `tests/test_money_and_hashing.py` | — | — |  |
| TQ-5 | Not recorded | #4 | `tests/conftest.py`, `tests/e2e/conftest.py` | — | — | Fresh SQLite file per test; CI on every push and pull request |
| TQ-6 | Not recorded | #2 | `tests/test_money_and_hashing.py`, `tests/test_schema.py` | — | 0001 |  |
| TQ-7 | Not recorded | #5, #8, #10, Stage 3 PR | — | brain-ingest, brain-refine, brain-query, local-check, simulate-transfer | — | All cases pass; summary in testing.md section 6 |
| TQ-8 | Not recorded | #5, #7, #10, Stage 3 PR | `tests/test_ci_checks.py`, `tests/test_admin_keys.py`, `tests/e2e/test_openapi_docs.py` | — | — | docs/defects.md: D-1 to D-6, each with a regression test; issues not yet filed |
| TQ-9 | Not recorded | #5 | `tests/e2e/test_security.py` | — | — | |
| TQ-10 | Not recorded | #2 | `tests/test_reconciliation.py` | — | 0002 |  |
| TQ-11 | Not recorded | #3 | `tests/test_performance.py` | — | — |  |
| TQ-12 | Not recorded | #2, #5 | `tests/test_durability.py`, `tests/test_crash_http.py` | — | — | |
| TQ-13 | Not recorded | #5 | — | — | — | docs/testing/inspection.md; rows for NFR-10, 14, 16, 17, 21 to re-check now that the API is merged |
