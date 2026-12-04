# Financial Ledger & Wallet API: system architecture and design

Release 1.0 (SRS v1.1, FR-1 to FR-5). Author: Gourav Nayak (API owner), 2026-12-04.

This is the entry point to the design documentation. It covers the whole system, the HTTP layer and the data model. The ledger core (service and repository layers) has its own document with the transfer sequence diagram and the class diagram: [ledger-core.md](ledger-core.md).

| Document | What it covers |
|---|---|
| This file | System context, layers, HTTP layer, reversal sequence, ER diagram, deployment, skills and CI |
| [ledger-core.md](ledger-core.md) | Ledger core components, transfer sequence diagram, class diagram, service guarantees |
| [ADR 0001](../adr/0001-money-representation.md) | Money as integer minor units |
| [ADR 0002](../adr/0002-ledger-schema.md) | Schema, posting model, hash-chain content |
| [ADR 0003](../adr/0003-idempotency-keys.md) | Idempotency keys |
| [ADR 0004](../adr/0004-concurrency-and-locking.md) | Concurrency with `BEGIN IMMEDIATE` |
| [ADR 0005](../adr/0005-http-api-design.md) | HTTP layer: raw JSON, error format, auth dependency, OpenAPI |

## 1. System context

```mermaid
flowchart LR
  subgraph clients["Clients"]
    PM["API client<br/>(Postman, Bruno, curl)"]
    ST["simulate-transfer skill<br/>(scripted FR walk-through)"]
    LC["local-check skill<br/>(setup check)"]
  end
  subgraph server["Ledger server: one process, 127.0.0.1:8000"]
    API["HTTP layer<br/>app/api.py (FastAPI)"]
    CORE["Ledger core<br/>app/ledger/ (service, reconciliation, repository)"]
  end
  ADM["Key tool<br/>python -m app.admin_keys"]
  DB[("SQLite file<br/>LEDGER_DB_PATH, WAL mode")]
  PM & ST & LC -- "HTTP + JSON" --> API
  API --> CORE --> DB
  ADM --> CORE
  subgraph knowledge["Team knowledge"]
    SK["Agent skills<br/>skills/"]
    BR["Second brain<br/>brain/ (Obsidian vault)"]
  end
  SK -. "reads and writes notes" .-> BR
  CI["GitHub Actions<br/>.github/workflows/ci.yml"] -. "lint, tests, skill and brain checks,<br/>local-check, secret scan" .-> server
```

- Only local clients can reach the server: it listens on 127.0.0.1 by default (NFR-14).
- Administrators get keys from the key tool on the server machine; the key is printed once and only its SHA-256 hash is stored (NFR-9a).
- FR-6 (cross-currency transfers) is not in release 1.0 (BR-9). The `fx_rates` table and the `FX_CLEARING` wallets exist in the schema so it can be added without a migration of existing tables.

## 2. Layers

```mermaid
flowchart TB
  R["Routes: app/api.py<br/>HTTP to service calls and back"]
  D["Docs: app/openapi_docs.py<br/>OpenAPI examples"]
  A["Access control: require_admin<br/>one FastAPI dependency"]
  S["Service: app/ledger/service.py<br/>money rules, idempotency, transactions"]
  REC["Reconciliation: app/ledger/reconciliation.py"]
  H["app/ledger/hashing.py · app/money.py · app/errors.py"]
  RP["Repository: app/ledger/repository.py<br/>the only SQL"]
  C["app/db/connection.py<br/>connections, PRAGMAs, migrations"]
  DB[("SQLite")]
  R --> A & S & REC
  R -.-> D
  A --> RP
  S --> H & RP
  REC --> H & RP
  RP --> DB
  C --> DB
```

| Layer | Files | Does | Never does |
|---|---|---|---|
| HTTP | `app/api.py`, `app/openapi_docs.py` | Parse JSON, reject unknown fields, read headers, call the service, map errors, document the API | Money rules, SQL (NFR-16) |
| Access control | `require_admin` in `app/api.py` | Check `X-Admin-Key` against active key hashes; runs before the route body (NFR-9, NFR-17) | Anything else |
| Service | `app/ledger/service.py`, `reconciliation.py`, `hashing.py`, `app/money.py` | Validate values, enforce business rules, run each money operation in one database transaction, idempotency | SQL, HTTP |
| Repository | `app/ledger/repository.py` | Every SQL statement, with bound parameters (NFR-12) | Business decisions |
| Database | `app/db/connection.py`, `app/db/migrations/001_init.sql` | WAL, `synchronous=FULL`, busy timeout, foreign keys, migrations, append-only triggers | |

`tests/test_admin_keys.py` fails if any module other than the repository and connection modules calls `execute`.

## 3. HTTP layer

### Endpoints (SRS Section 3.3)

| Method and path | FR | Headers | Success |
|---|---|---|---|
| `GET /health` | SK-5 | | 200 `{"status": "ok"}` |
| `POST /accounts` | FR-1.1 | | 201 account |
| `POST /accounts/{account_id}/wallets` | FR-1.2 | | 201 wallet |
| `GET /wallets/{wallet_id}` | FR-1.5 | | 200 wallet with balance |
| `POST /wallets/{wallet_id}/deposits` | FR-1.4 | `Idempotency-Key` | 201 transaction, entries, balances |
| `POST /transfers` | FR-2, FR-3 | `Idempotency-Key` | 201 transaction, entries, balances |
| `GET /wallets/{wallet_id}/entries?limit&after_id` | FR-4.6 | | 200 page of entries |
| `GET /transactions/{transaction_id}` | FR-4.7 | | 200 transaction, entries, `reversed_by` |
| `POST /transactions/{transaction_id}/reversal` | FR-4.2, FR-4.3 | `X-Admin-Key`, `Idempotency-Key` | 201 reversal |
| `GET /admin/reconciliation` | FR-5 | `X-Admin-Key` | 200 report, `PASS` or `FAIL` |

The OpenAPI document at `/docs` and `/openapi.json` has a request and response example for every endpoint (NFR-21).

### Errors

Every error body is `{"error": {"code": ..., "message": ...}}`, with no stack trace, SQL or file path (NFR-13).

| Status | Codes | Stored with the idempotency key? |
|---|---|---|
| 400 | `VALIDATION_ERROR`, `IDEMPOTENCY_KEY_REQUIRED`, `SAME_WALLET` | No |
| 401 | `UNAUTHORIZED` (missing, wrong or revoked admin key) | No |
| 404 | `ACCOUNT_NOT_FOUND`, `WALLET_NOT_FOUND`, `TRANSACTION_NOT_FOUND`, `NOT_FOUND` (no such route) | Yes, for the three entity codes |
| 405 | `METHOD_NOT_ALLOWED` (route exists, wrong method) | No |
| 409 | `WALLET_EXISTS`, `IDEMPOTENCY_KEY_REUSED`, `ALREADY_REVERSED` | Only `ALREADY_REVERSED` |
| 422 | `INSUFFICIENT_FUNDS`, `CURRENCY_MISMATCH`, `CANNOT_REVERSE_REVERSAL` | Yes |
| 500 | `INTERNAL_ERROR` (fixed message; only the exception class is logged) | No |
| 503 | `SERVICE_BUSY` (lock wait over 5 s), `SERVICE_UNAVAILABLE` (health) | No |

### Reversal sequence (admin-authenticated, keyed request)

The transfer sequence is in [ledger-core.md](ledger-core.md#transfer-sequence-post-transfers). The reversal shows the parts the HTTP layer adds: authentication first, then body validation, then the keyed service call.

```mermaid
sequenceDiagram
  autonumber
  actor Admin as Administrator (API client)
  participant API as app/api.py route
  participant Auth as require_admin
  participant Repo as LedgerRepository
  participant Svc as LedgerService
  participant DB as SQLite

  Admin->>API: POST /transactions/{id}/reversal<br/>X-Admin-Key, Idempotency-Key, {"reason": "..."}
  API->>Auth: Depends(require_admin)
  Auth->>Repo: active_admin_id(sha256(key))
  Repo->>DB: SELECT id FROM admin_keys WHERE key_hash = ? AND revoked_at IS NULL
  alt no active key
    Auth-->>Admin: 401 UNAUTHORIZED (before any idempotency lookup, NFR-9)
  end
  API->>API: read_body: JSON object with exactly "reason"
  alt unknown or missing field, bad JSON
    API-->>Admin: 400 VALIDATION_ERROR
  end
  API->>Svc: reverse(id, reason, admin_id, key + fingerprint)
  Svc->>DB: BEGIN IMMEDIATE (write lock, FR-3.1)
  Svc->>Repo: get_idempotency(key)
  alt key seen, same fingerprint
    Svc-->>Admin: stored status and body, Idempotent-Replayed: true
  else key seen, different fingerprint
    Svc-->>Admin: 409 IDEMPOTENCY_KEY_REUSED
  end
  Svc->>Repo: original transaction, existing reversal, admin still active
  alt not found, already reversed, or a reversal
    Svc->>DB: ROLLBACK TO savepoint, store the rejection with the key
    Svc-->>Admin: 404, 409 ALREADY_REVERSED or 422 CANNOT_REVERSE_REVERSAL
  end
  Svc->>DB: INSERT transaction (REVERSAL, reverses_id, admin_id, reason, hash chain)
  Svc->>DB: INSERT mirrored entries, UPDATE balances, INSERT idempotency record
  Svc->>DB: COMMIT
  Svc-->>API: Outcome(201, body)
  API-->>Admin: 201 transaction, entries, balances
```

## 4. Data model (ER diagram)

From `app/db/migrations/001_init.sql`. Money columns are `INTEGER` minor units with `CHECK (typeof(...) = 'integer')` (ADR 0001). IDs are UUID v4 text, except `ledger_entries.id`, which is an autoincrement integer used for paging.

```mermaid
erDiagram
  ACCOUNTS |o--o{ WALLETS : "owns (USER wallets)"
  WALLETS ||--o{ LEDGER_ENTRIES : "debited or credited by"
  TRANSACTIONS ||--|{ LEDGER_ENTRIES : "has two or more"
  TRANSACTIONS |o--o| TRANSACTIONS : "reversed at most once by"
  ADMIN_KEYS |o--o{ TRANSACTIONS : "authorises reversals"
  ADMIN_KEYS ||--o{ FX_RATES : "sets (FR-6, later)"
  FX_RATES |o--o{ TRANSACTIONS : "used by (FR-6, later)"
  TRANSACTIONS |o--o{ IDEMPOTENCY_KEYS : "is the stored result of"

  ACCOUNTS {
    text id PK "UUID"
    text name "1 to 100 chars"
    text created_at "UTC ISO 8601"
  }
  WALLETS {
    text id PK "UUID"
    text account_id FK "NULL for SYSTEM and FX_CLEARING"
    text currency "INR, USD or EUR"
    text kind "USER, SYSTEM or FX_CLEARING"
    integer balance_minor "USER wallets never below 0"
    text created_at
  }
  TRANSACTIONS {
    text id PK "UUID"
    integer seq UK "1..n, no gaps"
    text type "DEPOSIT, TRANSFER or REVERSAL"
    text reverses_id FK "UNIQUE; set only on a REVERSAL"
    text fx_rate_id FK "NULL in release 1.0"
    text admin_id FK "who made a reversal"
    text reason "required on a REVERSAL"
    text prev_hash "64 hex chars"
    text hash UK "SHA-256 chain"
    text created_at
  }
  LEDGER_ENTRIES {
    integer id PK "autoincrement"
    text transaction_id FK
    text wallet_id FK
    text direction "DEBIT or CREDIT"
    integer amount_minor "greater than 0"
    integer balance_after
  }
  ADMIN_KEYS {
    text id PK "UUID"
    text name
    text key_hash UK "SHA-256, never the key"
    text created_at
    text revoked_at "NULL while active"
  }
  FX_RATES {
    text id PK
    text base_currency
    text quote_currency
    integer rate_scaled
    text admin_id FK
    text created_at
  }
  IDEMPOTENCY_KEYS {
    text key PK "8 to 128 chars"
    text fingerprint "SHA-256 of method, path, body"
    integer status_code
    text response_body "stored JSON"
    text transaction_id FK "NULL for a stored rejection"
    text created_at
  }
```

Rules the database enforces itself, so a bug in the service cannot break them:

- `transactions`, `ledger_entries`, `idempotency_keys` and `fx_rates` are append-only: triggers reject every `UPDATE` and `DELETE` (FR-4.1). `accounts` and `wallets` cannot be deleted (BR-7).
- One wallet per account per currency (`UNIQUE (account_id, currency)`), and one SYSTEM and one FX_CLEARING wallet per currency (partial unique index).
- A USER wallet belongs to an account and never goes below zero; internal wallets have no account and may go negative (BR-2).
- A transaction is a `REVERSAL` exactly when `reverses_id` is set, and then `admin_id` and `reason` are required. `reverses_id` is `UNIQUE`, so a transaction can be reversed only once (FR-4.3, BR-8).
- Balance per transaction (debits equal credits), sequence gaps and the hash chain are checked by reconciliation (FR-5.2) rather than by constraints, because they span several rows.

## 5. Deployment and configuration

| Setting | Default | Notes |
|---|---|---|
| `LEDGER_DB_PATH` | none | Required. The server and the key tool refuse to start without it, so they never guess a file. |
| `LEDGER_HOST` / `LEDGER_PORT` | `127.0.0.1` / `8000` | NFR-14: local only unless changed on purpose. |

```bash
python -m venv .venv && source .venv/bin/activate
pip install fastapi uvicorn
export LEDGER_DB_PATH=ledger.db
python -m app.admin_keys create --name "Asha"   # prints the key once
python -m app                                    # http://127.0.0.1:8000/docs
```

One uvicorn process serves all requests. Each request gets its own SQLite connection in a worker thread; SQLite serialises writers (ADR 0004). The database file must be on a local disk, because WAL mode is not reliable on network file systems.

## 6. Skills, second brain and CI

| Skill | Folder | Purpose |
|---|---|---|
| brain-ingest | `skills/brain/brain-ingest/` | Turn one source into a research note in `brain/inbox/` (SK-2) |
| brain-refine | `skills/brain/brain-refine/` | File inbox notes into PARA folders, merge duplicates, fix links, update the index (SK-3) |
| brain-query | `skills/brain/brain-query/` | Answer questions and draft documents from the brain, citing notes (SK-4) |
| local-check | `skills/local-check/` | Install, build, test, start the server on a temporary database, call `/health` (SK-5) |
| simulate-transfer | `skills/simulate-transfer/` | Walk the FR scenario through the API and check balances (SK-6) |

The brain (`brain/`) is an Obsidian vault in PARA folders, with `index.md` as the entry point and `log.md` recording every skill run. ADRs cite its research notes.

CI (`.github/workflows/ci.yml`) runs on every push and pull request: `ruff`, the test suite with at least 85% coverage of `app/ledger`, the skill and brain checks, local-check against the real server, and a gitleaks secret scan.
