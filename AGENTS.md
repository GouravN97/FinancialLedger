# AGENTS.md

Rules for people and AI agents working on the Financial Ledger & Wallet API.

## Stack
- Python 3.11+, FastAPI, Pydantic, Uvicorn (C-1)
- SQLite is the only database (C-2)
- pytest and ruff; GitHub Actions CI

## Where docs live
| What | Where |
|---|---|
| Requirements | SRS v1.1 (the team's PDF; it overrides the OpenAPI document) |
| Ledger design and API contract | `docs/design/ledger-core.md` |
| Decisions | `docs/adr/` |
| Testing records | `docs/testing.md`, `docs/defects.md`, `docs/testing/` |
| Traceability | `docs/traceability.md` |
| Second brain | `brain/` (start at `brain/index.md`) |
| Agent skills | `skills/<name>/SKILL.md` |

## Rules
- **No SQL in routes.** Only `app/ledger/repository.py` and `app/db/connection.py` contain SQL (NFR-16).
- Money rules live only in the service layer (`app/ledger/service.py`, `app/ledger/reconciliation.py`).
- Money is integer minor units; never floating point (C-3).
- **Secrets never go into AI tools** (C-6). Administrator keys live only in client environment variables and as server-side hashes, never in the repository, a note, a log or a chat.
- **Every change goes through a PR**, with one approving review and CI passing (C-5).
- Tests always use a new temporary database (NFR-7, TQ-5).

## Check before opening a PR
```bash
python -m pip install pytest pytest-cov ruff fastapi uvicorn httpx
ruff check .
python -m pytest -q --cov=app/ledger --cov-fail-under=85
python scripts/check_skills.py
python scripts/check_brain.py
```
