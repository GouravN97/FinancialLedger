---
type: research
title: Error responses for HTTP APIs (RFC 9457 and OWASP)
tags: [api, errors, security]
requirements: [FR-2, NFR-11, NFR-13]
sources:
  - https://www.rfc-editor.org/rfc/rfc9457.html
  - https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html
author: GouravN97 (with Claude)
created: 2026-12-04
---

## Summary
A status code alone does not tell a program what went wrong, so an API needs one structured error body that every failure uses. RFC 9457 ("Problem Details", which replaced RFC 7807) standardises such a body: a `type` URI that identifies the kind of problem, a short `title`, the `status`, a human `detail`, and optional extra fields. The key idea is the split between a stable, machine-readable identifier that clients branch on and human text that clients only display. OWASP adds the security side: error bodies must not leak stack traces, SQL or other internals, and status codes must be semantically correct.

## Key points
- RFC 9457 says clients should not parse the human `detail` text; machine-readable meaning belongs in the type identifier or extension fields.
- Problem types can add their own fields (the RFC's example adds a balance), and clients ignore fields they do not know, so the format can grow.
- The `status` inside the body is only advisory; the real HTTP status must match it.
- The RFC's media type is `application/problem+json`, and it fits 4xx and 5xx responses best.
- OWASP: keep 500 responses opaque, use 401 for missing or wrong credentials and 403 for authenticated-but-not-allowed, and 503 to tell a client to retry later.
- OWASP: reject unexpected input rather than ignoring it, and validate type, length, range and format.

## How it applies to our project
- Our body `{"error": {"code", "message"}}` follows the same split: `code` is the stable identifier from the SRS table (`app/errors.py`), `message` is for people. It is not RFC 9457 itself: no `type` URI and `application/json` instead of `application/problem+json` (see ADR 0005).
- NFR-13: `app/api.py` turns every unexpected exception into `500 INTERNAL_ERROR` with a fixed message and logs only the exception's class name.
- NFR-11: unknown JSON fields are rejected with `400 VALIDATION_ERROR`, matching OWASP's "reject unexpected content".
- `503 SERVICE_BUSY` on a lock timeout tells the client to retry with the same `Idempotency-Key`, which is safe because of [[idempotency-keys]] (FR-2, FR-3).

## Related
- [[FR-2]] [[FR-3]]
- [[idempotency-keys]]
- [[api-key-authentication]]
