# ADR 0005: HTTP layer: raw JSON bodies, one error format, one auth dependency

- Status: Accepted
- Date: 2026-12-04 (records the design implemented in PR #6 and the API fixes PR)
- Author: Gourav Nayak (API owner)
- Requirements: FR-2.7, NFR-9, NFR-11, NFR-13, NFR-16, NFR-17, NFR-21

## Context
FastAPI's usual style declares a Pydantic model per request body and lets FastAPI validate it. Three of our requirements conflict with that default. Amounts must arrive at `parse_amount` exactly as sent, so `"100"` and `100.0` are rejected rather than converted (FR-2.7, ADR 0001); Pydantic's default mode converts them. Bad input must be `400 VALIDATION_ERROR` (NFR-11), but FastAPI answers with its own `422` body. Every error must use one body format and reveal no internals (NFR-13). Research: [[rest-error-design]], [[fastapi-openapi-extra]], [[api-key-authentication]], [[money-minor-units]].

## Decision
1. **Raw JSON bodies.** Routes read `await request.body()` and `read_body` in `app/api.py` checks that it is a JSON object with exactly the expected fields: unknown or missing fields are `400 VALIDATION_ERROR`. The decoded values go to the service unchanged, and the service validates types and ranges.
2. **One error format.** Every error is `{"error": {"code": ..., "message": ...}}`, where `code` comes from the SRS table in `app/errors.py`. Exception handlers convert `LedgerError`, FastAPI's validation errors (to 400), unknown routes (404) and any unexpected exception (500 `INTERNAL_ERROR`, fixed message, only the exception's class name logged).
3. **Routes stay thin.** Routes translate HTTP to `LedgerService` calls and back, with no money rules and no SQL. All SQL is in `app/ledger/repository.py`; `tests/test_admin_keys.py` fails if any other module calls `execute` (NFR-16).
4. **One access-control dependency.** `require_admin` is the only code that decides who is an administrator: it hashes the `X-Admin-Key` header and looks it up among active keys. Routes declare it with `Depends`, so FastAPI runs it before the route body and therefore before the idempotency lookup (NFR-9). Replacing it, for example with per-user login, changes no route (NFR-17).
5. **Hand-written OpenAPI.** Because there are no models, request schemas, headers and request/response examples are supplied per route through `openapi_extra` (`app/openapi_docs.py`), and FastAPI's unused 422 schema is removed (NFR-21). A test checks that the examples have the same fields as real responses.

## Consequences
- `"100"`, `100.0`, `1.5`, `true` and `null` are all rejected as amounts with `400 VALIDATION_ERROR`, and so are unknown fields; `tests/e2e/test_security.py` checks both through HTTP.
- The OpenAPI document has to be maintained by hand. The field-matching test makes drift fail CI rather than go unnoticed.
- Input validation lives in one place, the service layer, so it is the same for HTTP, the `simulate-transfer` skill and the unit tests.

## Alternatives considered
- **Pydantic models with `StrictInt` and `extra="forbid"`**: would also reject coercion and unknown fields, but splits validation between Pydantic and the service and still produces FastAPI's 422 body unless every handler is overridden. Rejected to keep one validation path.
- **RFC 9457 Problem Details (`application/problem+json`)**: a standard format, but the SRS fixes the `{"error": {"code", "message"}}` body and its code table. Our `code` plays the role of the RFC's `type`.
- **Admin check inside each route**: duplicated code, easy to forget on a new route, and it would run after the body is read. Rejected for NFR-17.
