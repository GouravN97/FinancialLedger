---
type: research
title: Idempotency keys for safe retries
tags: [api, idempotency, reliability]
requirements: [FR-2, FR-3]
sources:
  - docs/design/ledger-core.md
  - app/ledger/service.py
  - app/ledger/hashing.py
author: Claude (for Shive S Bhat)
created: 2026-11-28
---

## Summary
A client that gets no answer cannot tell whether its request was carried out, so it has to be able to retry safely. It sends the same `Idempotency-Key` with each attempt, and the server stores the first result under that key. A repeat of the same request gets the stored result back instead of moving money again. The same key with a different request is refused.

## Key points
- A key is 8 to 128 letters, digits, `-` or `_`; a money request without one is refused.
- The request fingerprint is a SHA-256 over the method, path and sorted-key JSON body.
- The key lookup, the money movement and the stored result share one `BEGIN IMMEDIATE` transaction.
- Business rejections (404, 409 `ALREADY_REVERSED`, 422) are stored with the key.
- Validation errors, 409 `IDEMPOTENCY_KEY_REUSED` and 503 are not stored.

## How it applies to our project
- `LedgerService._keyed` implements the behaviour for deposits, transfers and reversals (FR-2).
- The API layer adds the `Idempotent-Replayed: true` header when a result is replayed (FR-2).

## Related
- [[FR-2]] [[FR-3]]
- [[sqlite-transactions-and-locking]]
