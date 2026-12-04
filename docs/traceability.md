# Traceability matrix (SRS v1.1)

One row per requirement. ADR numbers refer to `docs/adr/`. "—" means none applies or none exists yet; the last column says what is open. A backticked name in the PR column is a branch whose pull request number is not yet known: replace it with the number once opened. `tests/test_performance.py` arrives with PR #3. **Issue numbers have not been recorded**: add them from GitHub. FR-6 (Low priority) is not implemented and is not listed.

| Requirement | Issue | PR | Test | Skill | ADR | Notes |
|---|---|---|---|---|---|---|
| FR-1.1 | Not recorded | #2; `quality/e2e` | `tests/test_ledger_service.py`, `tests/e2e/test_fr1_wallets.py` | — | 0002 | HTTP test skipped until the API is merged |
| FR-1.2 | Not recorded | #2; `quality/e2e` | `tests/test_ledger_service.py`, `tests/test_schema.py`, `tests/e2e/test_fr1_wallets.py` | simulate-transfer | 0002 | HTTP test skipped until the API is merged |
| FR-1.3 | Not recorded | #2 | `tests/test_schema.py` | — | 0002 |  |
| FR-1.4 | Not recorded | #2; `quality/e2e` | `tests/test_ledger_service.py`, `tests/e2e/test_fr1_wallets.py` | simulate-transfer | 0001 | HTTP test skipped until the API is merged |
| FR-1.5 | Not recorded | #2; `quality/e2e` | `tests/test_ledger_service.py`, `tests/test_reconciliation.py`, `tests/e2e/test_fr1_wallets.py` | simulate-transfer | 0002 | HTTP test skipped until the API is merged |
| FR-1.6 | Not recorded | #2; `quality/e2e` | `tests/test_ledger_service.py`, `tests/e2e/test_fr1_wallets.py` | — | — | HTTP test skipped until the API is merged |
| FR-2.1 | Not recorded | #2; `quality/e2e`, `quality/security` | `tests/test_ledger_service.py`, `tests/e2e/test_fr2_transfers.py`, `tests/e2e/test_security.py` | — | — | HTTP test skipped until the API is merged |
| FR-2.2 | Not recorded | #2; `quality/e2e`, `quality/security` | `tests/test_money_and_hashing.py`, `tests/e2e/test_fr2_transfers.py` | — | — | HTTP test skipped until the API is merged |
| FR-2.3 | Not recorded | #2; `quality/e2e`, `quality/security` | `tests/test_ledger_service.py`, `tests/e2e/test_fr2_transfers.py` | simulate-transfer | 0002 | HTTP test skipped until the API is merged |
| FR-2.4 | Not recorded | #2; `quality/e2e`, `quality/security` | `tests/test_ledger_service.py`, `tests/e2e/test_fr2_transfers.py` | simulate-transfer | — | HTTP test skipped until the API is merged |
| FR-2.5 | Not recorded | #2; `quality/e2e`, `quality/security` | `tests/test_ledger_service.py`, `tests/e2e/test_fr2_transfers.py` | — | — | HTTP test skipped until the API is merged |
| FR-2.6 | Not recorded | #2 | `tests/test_ledger_service.py`, `tests/test_concurrency_and_rollback.py` | — | — |  |
| FR-2.7 | Not recorded | #2; `quality/e2e`, `quality/security` | `tests/test_money_and_hashing.py`, `tests/test_ledger_service.py`, `tests/e2e/test_security.py` | — | 0001 | HTTP test skipped until the API is merged |
| FR-2.8 | Not recorded | #2; `quality/e2e`, `quality/security` | `tests/test_ledger_service.py`, `tests/e2e/test_fr2_transfers.py` | simulate-transfer | — | HTTP test skipped until the API is merged |
| FR-2.9 | Not recorded | #2; `quality/e2e`, `quality/security` | `tests/test_ledger_service.py`, `tests/e2e/test_fr2_transfers.py` | simulate-transfer | 0002 | HTTP test skipped until the API is merged |
| FR-2.10 | Not recorded | #2 | `tests/test_ledger_service.py` | — | — |  |
| FR-3.1 | Not recorded | #2 | `tests/test_concurrency_and_rollback.py` | simulate-transfer | 0002 |  |
| FR-3.2 | Not recorded | #2 | `tests/test_concurrency_and_rollback.py` | — | 0002 |  |
| FR-3.3 | Not recorded | #2 | `tests/test_concurrency_and_rollback.py` | — | 0002 |  |
| FR-3.4 | Not recorded | #2; `quality/e2e` | `tests/test_concurrency_and_rollback.py`, `tests/e2e/test_fr3_concurrency.py` | simulate-transfer | 0002 | HTTP test skipped until the API is merged |
| FR-3.5 | Not recorded | #2 | `tests/test_schema.py` | — | 0002 |  |
| FR-4.1 | Not recorded | #2 | `tests/test_schema.py` | — | 0002 |  |
| FR-4.2 | Not recorded | #2; `quality/e2e` | `tests/test_ledger_service.py`, `tests/test_schema.py`, `tests/e2e/test_fr4_history.py` | — | 0002 | Reversal over HTTP; HTTP test skipped until the API is merged |
| FR-4.3 | Not recorded | #2; `quality/e2e` | `tests/test_ledger_service.py`, `tests/test_schema.py`, `tests/e2e/test_fr4_history.py` | — | 0002 | HTTP test skipped until the API is merged |
| FR-4.4 | Not recorded | #2 | `tests/test_ledger_service.py`, `tests/test_money_and_hashing.py`, `tests/test_reconciliation.py` | — | 0002 |  |
| FR-4.5 | Not recorded | #2 | `tests/test_money_and_hashing.py` | — | 0002 |  |
| FR-4.6 | Not recorded | #2; `quality/e2e` | `tests/test_ledger_service.py`, `tests/e2e/test_fr4_history.py` | — | — | HTTP test skipped until the API is merged |
| FR-4.7 | Not recorded | #2; `quality/e2e` | `tests/test_ledger_service.py`, `tests/e2e/test_fr4_history.py` | — | — | HTTP test skipped until the API is merged |
| FR-5.1 | Not recorded | #2; `quality/e2e` | `tests/test_reconciliation.py`, `tests/e2e/test_fr5_reconciliation.py`, `tests/e2e/test_security.py` | simulate-transfer | 0002 | HTTP test skipped until the API is merged |
| FR-5.2 | Not recorded | #2 | `tests/test_reconciliation.py` | simulate-transfer | 0002 |  |
| FR-5.3 | Not recorded | #2 | `tests/test_reconciliation.py` | — | 0002 |  |
| FR-5.4 | Not recorded | #2 | `tests/test_reconciliation.py` | — | 0002 |  |
| NFR-1 | Not recorded | #3 (open) | `tests/test_performance.py` | — | — | Service level; see testing/performance.md |
| NFR-2 | Not recorded | #3 (open) | `tests/test_performance.py` | — | — | Service level |
| NFR-3 | Not recorded | #3 (open) | `tests/test_performance.py` | — | — | Service level |
| NFR-4 | Not recorded | #3 (open) | `tests/test_performance.py` | — | 0002 | Service level |
| NFR-5 | Not recorded | #2; `quality/crash-http` | `tests/test_durability.py`, `tests/test_crash_http.py` | — | — | Power loss: inspection |
| NFR-6 | Not recorded | #2 | `tests/test_durability.py`, `tests/test_concurrency_and_rollback.py` | — | 0002 |  |
| NFR-7 | Not recorded | #2 | `tests/conftest.py` | — | — |  |
| NFR-8 | Not recorded | #2 | `tests/test_money_and_hashing.py`, `tests/test_schema.py` | — | 0001 |  |
| NFR-9 | Not recorded | `quality/security` | `tests/e2e/test_security.py` | — | — | HTTP test skipped until the API is merged |
| NFR-9a | Not recorded | — | — | — | — | Open: key tool not on main |
| NFR-10 | Not recorded | `quality/security` | `tests/e2e/test_security.py`, `tests/test_simulate_transfer_skill.py` | simulate-transfer, local-check | — | Inspection pending in part |
| NFR-11 | Not recorded | `quality/security` | `tests/e2e/test_security.py` | — | — | HTTP test skipped until the API is merged |
| NFR-12 | Not recorded | `quality/inspection` | — | — | — | Inspection |
| NFR-13 | Not recorded | `quality/security` | `tests/e2e/test_security.py` | — | — | HTTP test skipped until the API is merged |
| NFR-14 | Not recorded | `quality/inspection` | — | — | — | Inspection pending |
| NFR-15 | Not recorded | `quality/ci` | — | — | — | gitleaks step in ci.yml; not yet run |
| NFR-16 | Not recorded | #7 | `tests/test_admin_keys.py::test_no_sql_outside_the_repository_and_connection_modules` | — | 0002, 0005 | All SQL in the repository; inspection row to re-check |
| NFR-17 | Not recorded | `quality/inspection` | — | — | — | Inspection pending |
| NFR-18 | Not recorded | `quality/ci` | — | — | — | Coverage gate in ci.yml; not yet run |
| NFR-19 | Not recorded | `quality/ci` | — | — | — | ruff in ci.yml |
| NFR-20 | Not recorded | `quality/skills` | `tests/test_local_check_skill.py` | local-check | — | Not yet passed on laptops or CI |
| NFR-21 | Not recorded | #7 | `tests/e2e/test_openapi_docs.py` | — | 0005 | Inspection row to re-check |
| SK-1 | Not recorded | #4; skills/brain/ group folder in the Stage 2 PR | `tests/test_ci_checks.py` | — | — |  |
| SK-2 | Not recorded | #2, #8 | — | brain-ingest | — | Evals: dry run only; three real ingest runs in #8 |
| SK-3 | Not recorded | #5, #8 | — | brain-refine | — | Cases 1 and 5 passed (#8); cases 2–4 dry run only |
| SK-4 | Not recorded | #6 | — | brain-query | — | Cases 1–5 passed, see `skills/brain/brain-query/evals/2026-12-04-run.md` |
| SK-5 | Not recorded | #5 | `tests/test_local_check_skill.py` | local-check | — | Case 1 passed on the real server (2026-12-04) |
| SK-6 | Not recorded | #2, #6 | `tests/test_simulate_transfer_skill.py` | simulate-transfer | — | Case 5 passed on the real server (2026-11-29) |
| SK-7 | Not recorded | #5, #6 | — | brain-ingest, brain-refine, brain-query, local-check, simulate-transfer | — |  |
| SK-8 | Not recorded | `quality/evals-defects` | — | brain-ingest, brain-refine, local-check, simulate-transfer | — | See each evals.md |
| TQ-1 | Not recorded | #2 | `tests/test_money_and_hashing.py`, `tests/test_ledger_service.py` | — | — |  |
| TQ-2 | Not recorded | #2 | `tests/test_concurrency_and_rollback.py` | — | — |  |
| TQ-3 | Not recorded | `quality/e2e` | `tests/e2e/test_fr1_wallets.py`, `tests/e2e/test_fr2_transfers.py`, `tests/e2e/test_fr3_concurrency.py`, `tests/e2e/test_fr4_history.py`, `tests/e2e/test_fr5_reconciliation.py` | — | — | HTTP test skipped until the API is merged; FR-6 not covered |
| TQ-4 | Not recorded | #2 | `tests/test_ledger_service.py`, `tests/test_concurrency_and_rollback.py`, `tests/test_money_and_hashing.py` | — | — |  |
| TQ-5 | Not recorded | `quality/ci` | `tests/conftest.py`, `tests/e2e/conftest.py` | — | — | CI not yet run |
| TQ-6 | Not recorded | #2 | `tests/test_money_and_hashing.py`, `tests/test_schema.py` | — | 0001 |  |
| TQ-7 | Not recorded | `quality/evals-defects` | — | brain-ingest, brain-refine, local-check, simulate-transfer | — | Incomplete |
| TQ-8 | Not recorded | `quality/evals-defects` | `tests/test_ci_checks.py` | — | — | Issues not yet filed |
| TQ-9 | Not recorded | `quality/security` | `tests/e2e/test_security.py` | — | — | HTTP test skipped until the API is merged |
| TQ-10 | Not recorded | #2 | `tests/test_reconciliation.py` | — | 0002 |  |
| TQ-11 | Not recorded | #3 (open) | `tests/test_performance.py` | — | — |  |
| TQ-12 | Not recorded | #2; `quality/crash-http` | `tests/test_durability.py`, `tests/test_crash_http.py` | — | — | HTTP test skipped until the API is merged |
| TQ-13 | Not recorded | `quality/inspection` | — | — | — | docs/testing/inspection.md |
