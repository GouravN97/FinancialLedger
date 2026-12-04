# ADR 0003: Idempotency keys for money-moving requests

- Status: Accepted
- Date: 2026-12-04 (records the design implemented in PR #2 and PR #6)
- Author: Gourav Nayak (API owner)
- Requirements: FR-2.1 to FR-2.6, FR-3.1, NFR-9

## Context
A client that sends a transfer and gets no answer (timeout, dropped connection, server restart) cannot tell whether the money moved. If it retries blindly, money can move twice; if it gives up, a payment can be lost. The ledger has to make retries safe for deposits, transfers and reversals. Research: [[idempotency-keys]], [[sqlite-transactions-and-locking]].

## Decision
1. Every money-moving request carries an `Idempotency-Key` header: 8 to 128 letters, digits, `-` or `_`. A missing key is `400 IDEMPOTENCY_KEY_REQUIRED`; a malformed one is `400 VALIDATION_ERROR`.
2. The server computes a fingerprint of the request: SHA-256 over the method, the path and the body as sorted-key JSON (`request_fingerprint` in `app/ledger/hashing.py`).
3. Looking up the key, doing the work and storing the result happen in **one** `BEGIN IMMEDIATE` transaction (`LedgerService._keyed`). Two simultaneous requests with the same key therefore cannot both run the work.
4. Same key and same fingerprint: return the stored status and body unchanged, with the header `Idempotent-Replayed: true`.
5. Same key, different fingerprint: `409 IDEMPOTENCY_KEY_REUSED`, nothing written.
6. Business rejections (404, `ALREADY_REVERSED`, the 422 codes) are stored with the key, so a retry gets the same rejection even if, say, the balance has since changed. Errors that say nothing about the request's outcome (400, 401, 409 `IDEMPOTENCY_KEY_REUSED`, 503, 500) are not stored, so the client can fix the problem and retry with the same key.
7. On reversals, the administrator key is checked before the idempotency lookup (NFR-9), so an unauthenticated caller cannot read a stored response by guessing a key.
8. Stored keys are kept: `idempotency_keys` has no UPDATE or DELETE.

## Consequences
- A client can retry any money request any number of times with the same key and the money moves at most once. `tests/e2e/test_fr2_transfers.py` checks replay, reuse and the missing-key case through HTTP.
- Taking the write lock before the lookup serialises keyed requests, which costs some throughput (see ADR 0004).
- The `idempotency_keys` table grows without limit. Acceptable for this release; a later release could expire keys after a fixed period.

## Alternatives considered
- **Key lookup before the transaction**: rejected. Two parallel requests with the same key could both miss the lookup and both move money.
- **Deduplicate by request body alone, without a key**: rejected. Two genuinely separate ₹100 transfers between the same wallets would look like duplicates.
- **Store every response, including 400 and 503**: rejected. A client that sent a malformed request, or hit a busy server, could never succeed with that key afterwards.
