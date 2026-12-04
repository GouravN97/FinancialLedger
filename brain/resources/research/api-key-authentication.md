---
type: research
title: API keys for administrator endpoints
tags: [api, security, authentication]
requirements: [FR-4, FR-5, NFR-9, NFR-10, NFR-17]
sources:
  - https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html
author: GouravN97 (with Claude)
created: 2026-12-04
---

## Summary
An API key is a shared secret that a client sends with each request to prove which client it is. OWASP's REST guidance is that keys travel in an HTTP header, never in the URL, because query strings end up in server logs and browser history. A missing or wrong key must give 401, not an empty 200, so a client can tell "not authenticated" apart from "no data". Keys must be revocable, and they are only one layer of defence for high-value operations.

## Key points
- Send keys in a header for every method; a key in `?apiKey=` is explicitly called out as wrong.
- 401 means authentication is missing or wrong; 403 means the caller is known but not allowed.
- Revoke a key when its holder misuses it; rate-limit with `429 Too Many Requests`.
- Do not rely on API keys alone for sensitive or high-value resources.
- Never return internal details in authentication errors.

## How it applies to our project
- Reversal (FR-4.2) and reconciliation (FR-5.1) need an `X-Admin-Key` header; `require_admin` in `app/api.py` is the only place that checks it (NFR-17), and it runs before the idempotency lookup (NFR-9).
- Only the SHA-256 hash of a key is stored (`key_hash` in `app/admin_keys.py`, NFR-9a); the key is printed once by `python -m app.admin_keys create` and never logged or returned (NFR-10).
- Missing, wrong and revoked keys all give the same `401 UNAUTHORIZED` and message, so an attacker cannot tell which one failed.
- Not done in release 1.0: rate limiting (429). The server listens on 127.0.0.1 only (NFR-14), which limits who can try keys.

## Related
- [[FR-4]] [[FR-5]]
- [[rest-error-design]]
