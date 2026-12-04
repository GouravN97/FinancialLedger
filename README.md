# FinancialLedger

Financial Ledger & Wallet API (CSE 303P): a REST API over a double-entry ledger in SQLite.

> **Status:** the ledger core, HTTP API, administrator key tool, tests, skills and CI are in place. Cross-currency transfers (FR-6) are not part of v1.0.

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
Keys are created by the server-side command-line key tool (NFR-9a), which shows a new key once; the database stores only its SHA-256 hash.
```bash
export LEDGER_DB_PATH=ledger.db                       # Windows PowerShell: $env:LEDGER_DB_PATH="ledger.db"
python -m app.admin_keys create --name "Your name"   # prints the admin id and the key (once)
python -m app.admin_keys list                         # ids, names and status; never keys
python -m app.admin_keys revoke <admin-id>
```
Put the key it shows into `LEDGER_ADMIN_KEY` in your shell.

## Running the server
```bash
python -m app            # needs LEDGER_DB_PATH; serves http://127.0.0.1:8000
```
The server listens on `127.0.0.1:8000` only (NFR-14); set `LEDGER_HOST` / `LEDGER_PORT` to change that explicitly. Interactive API docs are at `http://127.0.0.1:8000/docs`. In code, the app is built with `app.api.create_app(db_path)`.

Quick try (bash):
```bash
curl -s -X POST localhost:8000/accounts -H 'Content-Type: application/json' -d '{"name":"Asha"}'
curl -s -X POST localhost:8000/accounts/<account-id>/wallets -H 'Content-Type: application/json' -d '{"currency":"INR"}'
curl -s -X POST localhost:8000/wallets/<wallet-id>/deposits -H 'Idempotency-Key: dep-0001-asha' -H 'Content-Type: application/json' -d '{"amount_minor":50000}'
curl -s -X POST localhost:8000/transfers -H 'Idempotency-Key: trf-0001-asha' -H 'Content-Type: application/json' -d '{"source_wallet_id":"<a>","destination_wallet_id":"<b>","amount_minor":10000}'
curl -s localhost:8000/admin/reconciliation -H "X-Admin-Key: $LEDGER_ADMIN_KEY"
```

## Tests and checks
```bash
python -m pytest -q                                          # all tests except performance
python -m pytest -q --cov=app/ledger --cov-fail-under=85     # with coverage, as in CI
python -m pytest -m perf -s                                  # performance (after PR #3)
ruff check .
python scripts/check_skills.py && python scripts/check_brain.py
python skills/local-check/scripts/local_check.py             # full local check
```
Tests always use a new temporary database.

## Documentation
- `docs/design/ledger-core.md`: ledger design and API contract
- `docs/adr/`: decisions
- `docs/testing.md`: test plan, test cases, results and skill evals
- `docs/defects.md`: defect log with regression tests
- `docs/testing/`: inspection checklist and performance results
- `docs/traceability.md`: requirements to PRs, tests, skills and ADRs
- `AGENTS.md`: rules for contributors and AI agents
