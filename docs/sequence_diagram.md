sequenceDiagram
    title POST /transfers - idempotent, race-safe transfer
    participant Client
    participant API
    participant TransferService
    participant PostingService
    participant SQLite

    Client->>API: POST /transfers with Idempotency-Key header
    API->>API: Validate body, amount as integer paise above 0
    API->>TransferService: transfer(key, from, to, amount)
    TransferService->>SQLite: BEGIN IMMEDIATE (take write lock)
    TransferService->>SQLite: SELECT idempotency_keys WHERE key
    SQLite-->>TransferService: No row, new key
    TransferService->>SQLite: SELECT sender wallet balance
    SQLite-->>TransferService: Balance covers amount
    TransferService->>PostingService: post(debit sender, credit receiver)
    PostingService->>SQLite: INSERT transaction with chained hash
    PostingService->>SQLite: INSERT 2 ledger_entries, UPDATE balances
    TransferService->>SQLite: INSERT idempotency key, request hash, response
    TransferService->>SQLite: COMMIT
    TransferService-->>API: Transfer result
    API-->>Client: 201 Created, transfer JSON
