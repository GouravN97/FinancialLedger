# local-check evaluation cases (SK-8, TQ-7)

Cases 2 to 4 are automated in `tests/test_local_check_skill.py` against a stand-in server. Cases 1 and 5 need the real FastAPI server; run them on each team laptop and in CI (NFR-20).

| # | Setup | Expected result |
|---|---|---|
| 1 | Clean clone, API merged, dependencies installable | All five steps PASS, exit 0 |
| 2 | Server answers `503 SERVICE_UNAVAILABLE` on `/health` | `health` FAIL naming `SERVICE_UNAVAILABLE` |
| 3 | Server answers anything else (wrong body, HTTP 500) | `health` FAIL |
| 4 | Server exits during startup | `server` FAIL, `health` SKIP; the admin key is not in the output |
| 5 | `LEDGER_DB_PATH` already set to a real database | That file is not created or changed; the check uses a temporary database |

## Results

| Date | Case | Pass/Fail | Notes | Run by |
|---|---|---|---|---|
| 2026-12-04 | 1 | Pass | Real FastAPI server on main after PR #6; install, build, tests, server, health all PASS, exit 0 | Gourav Nayak |
| 2026-11-28 | 2–4 | Pass | `tests/test_local_check_skill.py`, 5 tests, stand-in server | Claude (AI), for Shive |
| 2026-11-28 | 5 | Pass | `LEDGER_DB_PATH` pointed at a missing file; it was not created (stand-in API) | Claude (AI), for Shive |
