# POST /transfers sequence

```mermaid
sequenceDiagram
  participant C as Client
  participant A as API (FastAPI)
  participant T as TransferService
  participant P as PostingService
  participant D as SQLite
  C->>A: POST /transfers + Idempotency-Key
  A->>A: Validate body, amount as integer paise > 0
  A->>T: transfer(key, from, to, amount)
  T->>D: BEGIN IMMEDIATE (take write lock)
  T->>D: SELECT idempotency_keys WHERE key
  alt Key seen, same request hash
    D-->>T: Stored response
    T->>D: ROLLBACK (nothing written)
    T-->>A: Stored response
    A-->>C: Same result replayed, no new entries
  else Key seen, different payload
    T->>D: ROLLBACK
    A-->>C: 4xx idempotency key conflict
  else New key
    T->>D: SELECT sender wallet balance
    alt Insufficient funds
      T->>D: ROLLBACK
      A-->>C: 422 insufficient funds
    else Balance covers amount
      T->>P: post(debit sender, credit receiver)
      P->>D: INSERT transaction with chained hash
      P->>D: INSERT 2 ledger_entries, UPDATE balances
      T->>D: INSERT key, request hash, response
      T->>D: COMMIT
      T-->>A: Transfer result
      A-->>C: 201 Created, transfer JSON
    end
  end
```
