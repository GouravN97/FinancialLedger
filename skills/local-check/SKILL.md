---
name: local-check
description: Check that the Financial Ledger API works on this machine — install, build, run the tests, start the server on a temporary database with a generated admin key, and call GET /health. Use after cloning, before a push or demo, or when asked to "run local-check" or "check my setup".
---

# local-check

Runs the SK-5 workflow and reports PASS or FAIL for each step. It must pass on every team machine and in CI (NFR-20).

Background: [[sqlite-transactions-and-locking]] (why the database must be a file on a local disk).

## Steps
1. From the repository root run:
   ```bash
   python skills/local-check/scripts/local_check.py
   ```
2. The script does, in order:
   1. **install**: `pip install` of the project's dependencies;
   2. **build**: byte-compiles `app/`, `scripts/` and `skills/`;
   3. **tests**: `python -m pytest -q`;
   4. **server**: creates a temporary database, registers a newly generated administrator key (only its hash is stored) and starts the API on a free port of 127.0.0.1;
   5. **health**: calls `GET /health`. `200 {"status": "ok"}` passes. `503 SERVICE_UNAVAILABLE` is reported as a failed step with that code. Any other answer fails.
3. Report to the user every step with PASS, FAIL or SKIP, and for a FAIL the detail line. Exit code 0 means no step failed.

Options: `--skip-install` (offline, dependencies already present) and `--skip-tests`. A skipped step is reported as SKIP; say so, and do not call that a full pass.

## Rules
- Never uses `LEDGER_DB_PATH` from your environment; the database is new and deleted afterwards (NFR-7).
- Never print or repeat the generated key (C-6, NFR-10).

## Evaluation
See `evals/evals.md` (SK-8, TQ-7).
