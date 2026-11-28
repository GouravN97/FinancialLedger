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
