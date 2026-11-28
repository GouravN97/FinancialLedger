# FinancialLedger

Financial Ledger & Wallet API (CSE 303P): a REST API over a double-entry ledger in SQLite.

> **Status:** the ledger core, tests, skills and CI are in place. The FastAPI routes and the administrator key tool are not merged yet, so the server cannot be started from this branch.

## Setup
Python 3.11 or newer.
```bash
git clone https://github.com/GouravN97/FinancialLedger.git
cd FinancialLedger
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install pytest pytest-cov ruff fastapi uvicorn httpx
```

## Environment variables
| Variable | Used by | Meaning |
|---|---|---|
| `LEDGER_DB_PATH` | server | Path of the SQLite database file, on a local disk. The server refuses to start without it. |
| `LEDGER_ADMIN_KEY` | clients (for example `simulate-transfer`) | Your administrator key, sent as `X-Admin-Key`. Never commit it or paste it into a chat or AI tool. |

## Creating the first administrator key
Keys are created by the server-side command-line key tool (NFR-9a), which shows a new key once; the database stores only its SHA-256 hash. **The tool arrives with the API pull request; add its command here.** Put the key it shows into `LEDGER_ADMIN_KEY` in your shell.

## Running the server
The server listens on `127.0.0.1:8000` only. **Add the start command here when the API is merged.** The tests expect the factory `create_app(db_path)` in `app.api`.

## Tests and checks
```bash
python -m pytest -q                                          # all tests except performance
python -m pytest -q --cov=app/ledger --cov-fail-under=85     # with coverage, as in CI
python -m pytest -m perf -s                                  # performance (after PR #3)
ruff check .
python scripts/check_skills.py && python scripts/check_brain.py
python skills/local-check/scripts/local_check.py             # full local check
```
Tests always use a new temporary database. HTTP tests are reported as skipped until the API exists.

## Documentation
- `docs/design/ledger-core.md`: ledger design and API contract
- `docs/adr/`: decisions
- `docs/testing/`: inspection, performance and defects
- `docs/traceability.md`: requirements to PRs, tests, skills and ADRs
- `AGENTS.md`: rules for contributors and AI agents
