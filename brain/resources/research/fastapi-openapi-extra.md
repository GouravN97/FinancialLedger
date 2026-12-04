---
type: research
title: Documenting raw-body routes in FastAPI with openapi_extra
tags: [api, fastapi, openapi, documentation]
requirements: [FR-2, NFR-11, NFR-21]
sources:
  - https://fastapi.tiangolo.com/advanced/path-operation-advanced-configuration/
author: GouravN97 (with Claude)
created: 2026-12-04
---

## Summary
FastAPI normally builds the OpenAPI document from Pydantic models in a route's signature. A route that reads `await request.body()` itself has no model, so FastAPI documents no request body at all. The `openapi_extra` argument of a route decorator fixes this: FastAPI deep-merges that dictionary into the generated operation, so a route can declare its request schema, headers, responses and examples by hand. The FastAPI docs show exactly this pattern for a body that is "read directly as bytes" and parsed by the route's own code.

## Key points
- `openapi_extra` is deep-merged into the operation FastAPI generates; nested dictionaries merge rather than replace.
- The docs' example declares a `requestBody` schema in `openapi_extra` and parses the raw bytes in the function, with no Pydantic model.
- FastAPI calls `openapi_extra` a low-level extension point; the usual way to add responses is the `responses=` argument.
- `include_in_schema=False` hides a route from the document; `operation_id` sets a custom operation id.
- FastAPI's default description for a success response is "Successful Response".

## How it applies to our project
- Our routes read raw JSON so that `"100"` and `100.0` reach `parse_amount` unchanged and are rejected (FR-2.7, ADR 0001); a Pydantic model would coerce them first.
- `app/openapi_docs.py` builds each route's `openapi_extra`: request example, `Idempotency-Key` and `X-Admin-Key` headers, a success example and one example per error code (NFR-21).
- FastAPI also adds its own "422 Validation Error" response to routes with parameters. We never send that body (bad input is `400 VALIDATION_ERROR`, NFR-11), so `create_app` removes it from the document.
- `tests/e2e/test_openapi_docs.py` checks that every example has the same fields as the real response.

## Related
- [[FR-2]]
- [[money-minor-units]]
- [[rest-error-design]]
