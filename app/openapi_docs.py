"""OpenAPI request and response examples for every route (NFR-21).

Routes read their bodies as raw JSON (FR-2.7), so FastAPI cannot infer
request or response schemas from models. This module supplies them as
`openapi_extra`, which FastAPI merges into each operation of /openapi.json.

Response examples have the same fields as the real responses;
tests/e2e/test_openapi_docs.py fails if the two drift apart.
"""

from __future__ import annotations

from app.errors import STATUS_BY_CODE
from app.ledger.hashing import GENESIS_HASH
from app.ledger.reconciliation import CHECKS

# Made-up identifiers, used consistently across the examples.
ACCOUNT_ID = "5b0e2f6a-3c1d-4e8b-9a77-1f2e3d4c5b6a"
WALLET_ID = "8c2d4e6f-1a3b-4c5d-8e9f-0a1b2c3d4e5f"
OTHER_WALLET_ID = "f1a9b8c7-d6e5-4f43-a2b1-c0d9e8f7a6b5"
SYSTEM_WALLET_ID = "00000000-0000-4000-8000-000000000001"
TRANSACTION_ID = "3e7a9c1b-5d2f-4a6e-8b0c-9d1e2f3a4b5c"
REVERSAL_ID = "9a8b7c6d-5e4f-4a3b-8c2d-1e0f9a8b7c6d"
ADMIN_ID = "c0ffee00-1234-4abc-8def-0123456789ab"
HASH = "6f1c2a9e" * 8
NOW = "2026-12-04T10:15:30.123Z"

ACCOUNT = {"id": ACCOUNT_ID, "name": "Asha", "created_at": NOW}
NEW_WALLET = {"id": WALLET_ID, "account_id": ACCOUNT_ID, "currency": "INR",
              "balance_minor": 0, "created_at": NOW}
WALLET = {"id": WALLET_ID, "account_id": ACCOUNT_ID, "currency": "INR", "kind": "USER",
          "balance_minor": 40000, "created_at": NOW}


def _posting(tx_type: str, legs: list[tuple[str, str, int, int]], *, tx_id: str = TRANSACTION_ID,
             seq: int = 2, reverses_id: str | None = None, admin_id: str | None = None,
             reason: str | None = None) -> dict:
    """The body of a successful deposit, transfer or reversal (201)."""
    entries = [{"id": i, "wallet_id": w, "direction": d, "amount_minor": a, "balance_after": b}
               for i, (w, d, a, b) in enumerate(legs, start=seq * 2 - 1)]
    return {
        "transaction": {"id": tx_id, "seq": seq, "type": tx_type, "reverses_id": reverses_id,
                        "admin_id": admin_id, "reason": reason, "created_at": NOW, "hash": HASH},
        "entries": entries,
        "balances": {w: b for w, _, _, b in legs if w != SYSTEM_WALLET_ID},
    }


DEPOSIT = _posting("DEPOSIT", [(SYSTEM_WALLET_ID, "DEBIT", 50000, -50000),
                               (WALLET_ID, "CREDIT", 50000, 50000)], seq=1)
TRANSFER = _posting("TRANSFER", [(WALLET_ID, "DEBIT", 10000, 40000),
                                 (OTHER_WALLET_ID, "CREDIT", 10000, 10000)])
REVERSAL = _posting("REVERSAL", [(WALLET_ID, "CREDIT", 10000, 50000),
                                 (OTHER_WALLET_ID, "DEBIT", 10000, 0)],
                    tx_id=REVERSAL_ID, seq=3, reverses_id=TRANSACTION_ID, admin_id=ADMIN_ID,
                    reason="entered twice")

ENTRIES = {
    "wallet_id": WALLET_ID,
    "entries": [
        {"id": 2, "transaction_id": "7d6c5b4a-3f2e-4d1c-8b0a-9f8e7d6c5b4a", "seq": 1, "type": "DEPOSIT",
         "direction": "CREDIT", "amount_minor": 50000, "balance_after": 50000, "created_at": NOW},
        {"id": 3, "transaction_id": TRANSACTION_ID, "seq": 2, "type": "TRANSFER",
         "direction": "DEBIT", "amount_minor": 10000, "balance_after": 40000, "created_at": NOW},
    ],
    "next_after_id": None,
}

TRANSACTION = {
    "id": TRANSACTION_ID, "seq": 2, "type": "TRANSFER", "reverses_id": None, "fx_rate_id": None,
    "admin_id": None, "reason": None, "prev_hash": "a3b4c5d6" * 8, "hash": HASH, "created_at": NOW,
    "entries": [
        {"id": 3, "wallet_id": WALLET_ID, "direction": "DEBIT", "amount_minor": 10000, "balance_after": 40000},
        {"id": 4, "wallet_id": OTHER_WALLET_ID, "direction": "CREDIT", "amount_minor": 10000,
         "balance_after": 10000},
    ],
    "reversed_by": None,
}

RECONCILIATION = {
    "status": "PASS",
    "checks": {name: {"description": desc, "passed": True, "discrepancies": []} for name, desc in CHECKS},
    "totals": {"INR": {"debits_minor": 60000, "credits_minor": 60000}},
    "transactions_checked": 2,
    "latest_seq": 2,
    "latest_hash": HASH,
    "checked_at": NOW,
}
assert GENESIS_HASH != HASH  # the example hash is not mistaken for the empty ledger's

ERROR_MESSAGES = {
    "VALIDATION_ERROR": "unknown field: amount",
    "IDEMPOTENCY_KEY_REQUIRED": "the Idempotency-Key header is required",
    "SAME_WALLET": "source and destination must be different wallets",
    "UNAUTHORIZED": "administrator key is missing, wrong or revoked",
    "ACCOUNT_NOT_FOUND": f"account {ACCOUNT_ID} does not exist",
    "WALLET_NOT_FOUND": f"wallet {WALLET_ID} does not exist",
    "TRANSACTION_NOT_FOUND": f"transaction {TRANSACTION_ID} does not exist",
    "WALLET_EXISTS": "account already has a INR wallet",
    "IDEMPOTENCY_KEY_REUSED": "this Idempotency-Key was already used for a different request",
    "ALREADY_REVERSED": "this transaction has already been reversed",
    "INSUFFICIENT_FUNDS": f"wallet {WALLET_ID} has insufficient funds",
    "CURRENCY_MISMATCH": "cannot transfer INR to a USD wallet",
    "CANNOT_REVERSE_REVERSAL": "a reversal cannot be reversed",
    "SERVICE_UNAVAILABLE": "the database is not reachable",
}

STATUS_TEXT = {200: "OK", 201: "Created", 400: "Bad request", 401: "Not authenticated",
               404: "Not found", 409: "Conflict", 422: "Rejected by a business rule",
               503: "Service unavailable"}


def doc(*, ok: tuple[int, dict], errors: tuple[str, ...], request: dict | None = None,
        keyed: bool = False, admin: bool = False, query: tuple[dict, ...] = ()) -> dict:
    """openapi_extra for one route: request example, headers, and response examples.

    `ok` is the success status and an example body. `errors` are SRS error codes
    the route can return; each becomes an example under its HTTP status.
    """
    extra: dict = {"parameters": list(query), "responses": {}}
    if keyed:
        extra["parameters"].append({"name": "Idempotency-Key", "in": "header", "required": True,
                                    "schema": {"type": "string", "minLength": 8, "maxLength": 128},
                                    "example": "3f6c2b1e-transfer-0001"})
    if admin:
        extra["parameters"].append({"name": "X-Admin-Key", "in": "header", "required": True,
                                    "schema": {"type": "string"},
                                    "description": "Administrator key from `python -m app.admin_keys create`"})
    if request is not None:
        extra["requestBody"] = {"required": True, "content": {"application/json": {
            "schema": {"type": "object", "additionalProperties": False,
                       "properties": {k: {"type": "integer" if isinstance(v, int) else "string"}
                                      for k, v in request.items()},
                       "required": list(request)},
            "example": request}}}

    status, body = ok
    ok_response = {"description": STATUS_TEXT[status], "content": {"application/json": {"example": body}}}
    if keyed:
        ok_response["headers"] = {"Idempotent-Replayed": {
            "description": "`true` when this is the stored response to an earlier request with the same key",
            "schema": {"type": "string", "enum": ["true"]}}}
    extra["responses"][str(status)] = ok_response

    for code in errors:
        err_status = STATUS_BY_CODE[code]  # KeyError here means a code not in the SRS table
        entry = extra["responses"].setdefault(str(err_status), {
            "description": STATUS_TEXT[err_status], "content": {"application/json": {"examples": {}}}})
        entry["content"]["application/json"]["examples"][code] = {
            "summary": code, "value": {"error": {"code": code, "message": ERROR_MESSAGES[code]}}}
    return extra


def query_param(name: str, description: str, example: int, minimum: int, maximum: int | None = None) -> dict:
    schema = {"type": "integer", "minimum": minimum}
    if maximum is not None:
        schema["maximum"] = maximum
    return {"name": name, "in": "query", "required": False, "description": description,
            "schema": schema, "example": example}


def drop_fastapi_validation_responses(schema: dict) -> dict:
    """Remove FastAPI's automatic "422 Validation Error" responses.

    This API answers bad input with 400 VALIDATION_ERROR (NFR-11), never with
    FastAPI's 422 body. A 422 documented here is a business rejection such as
    INSUFFICIENT_FUNDS, so only FastAPI's own schema is removed from it.
    """
    ref = "#/components/schemas/HTTPValidationError"
    for ops in schema.get("paths", {}).values():
        for op in ops.values():
            response = op.get("responses", {}).get("422")
            content = (response or {}).get("content", {}).get("application/json", {})
            if content.get("schema", {}).get("$ref") == ref:
                del content["schema"]
                if "examples" not in content:
                    del op["responses"]["422"]
                else:
                    response["description"] = STATUS_TEXT[422]
    components = schema.get("components", {}).get("schemas", {})
    for name in ("HTTPValidationError", "ValidationError"):
        components.pop(name, None)
    if "components" in schema and not components:
        schema["components"].pop("schemas", None)
        if not schema["components"]:
            del schema["components"]
    return schema
