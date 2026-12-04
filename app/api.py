"""HTTP API for the Financial Ledger (SRS v1.1 Section 3, FR-1 to FR-5).

    from app.api import create_app
    app = create_app("ledger.db")          # or create_app() with LEDGER_DB_PATH set

Routes only translate HTTP to LedgerService calls and back. They contain no
SQL and no money rules (NFR-16): SQL is in app/ledger/repository.py, and
money rules are in the rest of app/ledger/.

Request bodies are read as raw JSON and passed to the service unchanged, so
"100" and 100.0 are never coerced into 100 (FR-2.7, ADR 0001). Unknown
fields are rejected (NFR-11). Every error has the body
{"error": {"code": ..., "message": ...}} and never contains a stack trace,
SQL or a file path (NFR-13).

FR-6 (cross-currency) is not part of release 1.0 (BR-9), so the FX-rate
routes are not served.
"""

from __future__ import annotations

import json
import logging
import os
import sqlite3
from collections.abc import Callable
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.concurrency import run_in_threadpool
from starlette.exceptions import HTTPException as StarletteHTTPException

from app import openapi_docs as ex
from app.admin_keys import key_hash
from app.db.connection import connect, init_db
from app.errors import LedgerError
from app.ledger.hashing import request_fingerprint
from app.ledger.reconciliation import reconcile
from app.ledger.repository import LedgerRepository
from app.ledger.service import (
    DEFAULT_PAGE_SIZE,
    MAX_PAGE_SIZE,
    IdempotencyRequest,
    LedgerService,
    Outcome,
)
from app.openapi_docs import doc, drop_fastapi_validation_responses, query_param

log = logging.getLogger("ledger.api")


def error_response(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse({"error": {"code": code, "message": message}}, status_code=status)


def outcome_response(out: Outcome) -> JSONResponse:
    headers = {"Idempotent-Replayed": "true"} if out.replayed else {}
    return JSONResponse(out.body, status_code=out.status, headers=headers)


# ---------------------------------------------------------------- request helpers

async def read_body(request: Request, required: tuple[str, ...]) -> dict[str, Any]:
    """Parse the body as a JSON object with exactly the `required` fields (NFR-11)."""
    raw = await request.body()
    try:
        body = json.loads(raw) if raw else None
    except ValueError:
        raise LedgerError("VALIDATION_ERROR", "the request body is not valid JSON") from None
    if not isinstance(body, dict):
        raise LedgerError("VALIDATION_ERROR", "the request body must be a JSON object")
    unknown = sorted(set(body) - set(required))
    if unknown:
        raise LedgerError("VALIDATION_ERROR", f"unknown field: {unknown[0][:40]}")
    missing = [f for f in required if f not in body]
    if missing:
        raise LedgerError("VALIDATION_ERROR", f"missing field: {missing[0]}")
    return body


def idempotency(request: Request, body: dict) -> IdempotencyRequest:
    """Idempotency-Key header plus the FR-2.2 fingerprint of this request."""
    return IdempotencyRequest(
        request.headers.get("Idempotency-Key"),
        request_fingerprint(request.method, request.url.path, body),
    )


def query_int(request: Request, name: str, default: int | None) -> int | None:
    value = request.query_params.get(name)
    if value is None:
        return default
    try:
        return int(value)
    except ValueError:
        raise LedgerError("VALIDATION_ERROR", f"{name} must be a whole number") from None


# ---------------------------------------------------------------- the app

def create_app(db_path: str | Path | None = None) -> FastAPI:
    """Build the API on the SQLite file at db_path (or LEDGER_DB_PATH).

    Refuses to start without a database path, so it never guesses a file.
    The schema is brought up to date on start (DB-3).
    """
    path = db_path or os.environ.get("LEDGER_DB_PATH")
    if not path:
        raise RuntimeError("Set LEDGER_DB_PATH (or pass db_path) before starting the ledger API")
    path = str(path)
    init_db(path).close()

    app = FastAPI(
        title="Financial Ledger & Wallet API",
        version="1.0.0",
        description="Double-entry wallet ledger. Amounts are integer minor units (₹100.50 = 10050).",
    )

    # NFR-21: every route documents an example request and response (app/openapi_docs.py).
    default_openapi = app.openapi

    def openapi() -> dict:
        if app.openapi_schema is None:
            drop_fastapi_validation_responses(default_openapi())
        return app.openapi_schema

    app.openapi = openapi

    def with_service(work: Callable[[LedgerService], Any]):
        """Run work on its own connection in a worker thread (FR-3: one connection per request)."""
        def run():
            conn = connect(path)
            try:
                return work(LedgerService(conn))
            finally:
                conn.close()
        return run_in_threadpool(run)

    # ------------------------------------------------------------ access control
    # NFR-17: the only place that decides who is an administrator. Replace this
    # dependency to add per-user login later; no route logic has to change.

    def require_admin(request: Request) -> str:
        key = request.headers.get("X-Admin-Key")
        if not key:
            raise LedgerError("UNAUTHORIZED", "administrator key is missing, wrong or revoked")
        conn = connect(path)
        try:
            admin_id = LedgerRepository(conn).active_admin_id(key_hash(key))
        finally:
            conn.close()
        if admin_id is None:
            raise LedgerError("UNAUTHORIZED", "administrator key is missing, wrong or revoked")
        return admin_id

    # ------------------------------------------------------------ error handlers

    @app.exception_handler(LedgerError)
    async def ledger_error(_request: Request, err: LedgerError):
        return error_response(err.status, err.code, err.message)

    @app.exception_handler(RequestValidationError)
    async def validation_error(_request: Request, _err: RequestValidationError):
        return error_response(400, "VALIDATION_ERROR", "the request is not valid")

    @app.exception_handler(StarletteHTTPException)
    async def http_error(_request: Request, err: StarletteHTTPException):
        codes = {404: "NOT_FOUND", 405: "METHOD_NOT_ALLOWED"}
        return error_response(err.status_code, codes.get(err.status_code, "HTTP_ERROR"),
                              "no such endpoint" if err.status_code == 404 else "request not allowed")

    @app.exception_handler(Exception)
    async def unexpected_error(_request: Request, err: Exception):
        log.error("unexpected error: %s", type(err).__name__)  # details stay out of the response
        return error_response(500, "INTERNAL_ERROR", "something went wrong; the request was not completed")

    # ------------------------------------------------------------ health (SK-5)

    @app.get("/health", tags=["health"], summary="Check the server and database",
             openapi_extra=doc(ok=(200, {"status": "ok"}), errors=("SERVICE_UNAVAILABLE",)))
    async def health():
        def check():
            conn = connect(path)
            try:
                LedgerRepository(conn).ping()
            finally:
                conn.close()
        try:
            await run_in_threadpool(check)
        except (sqlite3.Error, OSError):
            return error_response(503, "SERVICE_UNAVAILABLE", "the database is not reachable")
        return {"status": "ok"}

    # ------------------------------------------------------------ FR-1 accounts and wallets

    @app.post("/accounts", status_code=201, tags=["accounts"], summary="Create an account (FR-1.1)",
              openapi_extra=doc(request={"name": "Asha"}, ok=(201, ex.ACCOUNT),
                                errors=("VALIDATION_ERROR",)))
    async def create_account(request: Request):
        body = await read_body(request, ("name",))
        return JSONResponse(await with_service(lambda s: s.create_account(body["name"])), status_code=201)

    @app.post("/accounts/{account_id}/wallets", status_code=201, tags=["accounts"],
              summary="Create a wallet in a currency (FR-1.2)",
              openapi_extra=doc(request={"currency": "INR"}, ok=(201, ex.NEW_WALLET),
                                errors=("VALIDATION_ERROR", "ACCOUNT_NOT_FOUND", "WALLET_EXISTS")))
    async def create_wallet(account_id: str, request: Request):
        body = await read_body(request, ("currency",))
        wallet = await with_service(lambda s: s.create_wallet(account_id, body["currency"]))
        return JSONResponse(wallet, status_code=201)

    @app.get("/wallets/{wallet_id}", tags=["wallets"], summary="Read a wallet and its balance (FR-1.5)",
             openapi_extra=doc(ok=(200, ex.WALLET), errors=("VALIDATION_ERROR", "WALLET_NOT_FOUND")))
    async def get_wallet(wallet_id: str):
        return await with_service(lambda s: s.get_wallet(wallet_id))

    @app.post("/wallets/{wallet_id}/deposits", status_code=201, tags=["wallets"],
              summary="Deposit into a wallet; needs Idempotency-Key (FR-1.4)",
              openapi_extra=doc(request={"amount_minor": 50000}, ok=(201, ex.DEPOSIT), keyed=True,
                                errors=("VALIDATION_ERROR", "IDEMPOTENCY_KEY_REQUIRED", "WALLET_NOT_FOUND",
                                        "IDEMPOTENCY_KEY_REUSED")))
    async def deposit(wallet_id: str, request: Request):
        body = await read_body(request, ("amount_minor",))
        idem = idempotency(request, body)
        return outcome_response(await with_service(lambda s: s.deposit(wallet_id, body["amount_minor"], idem)))

    # ------------------------------------------------------------ FR-2 / FR-3 transfers

    @app.post("/transfers", status_code=201, tags=["transfers"],
              summary="Transfer between two wallets; needs Idempotency-Key (FR-2, FR-3)",
              openapi_extra=doc(request={"source_wallet_id": ex.WALLET_ID, "destination_wallet_id": ex.OTHER_WALLET_ID,
                                         "amount_minor": 10000},
                                ok=(201, ex.TRANSFER), keyed=True,
                                errors=("VALIDATION_ERROR", "IDEMPOTENCY_KEY_REQUIRED", "SAME_WALLET",
                                        "WALLET_NOT_FOUND", "IDEMPOTENCY_KEY_REUSED", "INSUFFICIENT_FUNDS",
                                        "CURRENCY_MISMATCH")))
    async def transfer(request: Request):
        body = await read_body(request, ("source_wallet_id", "destination_wallet_id", "amount_minor"))
        idem = idempotency(request, body)
        return outcome_response(await with_service(lambda s: s.transfer(
            body["source_wallet_id"], body["destination_wallet_id"], body["amount_minor"], idem)))

    # ------------------------------------------------------------ FR-4 history and reversal

    @app.get("/wallets/{wallet_id}/entries", tags=["history"],
             summary="A wallet's ledger entries in sequence order (FR-4.6)",
             openapi_extra=doc(ok=(200, ex.ENTRIES), errors=("VALIDATION_ERROR", "WALLET_NOT_FOUND"),
                               query=(query_param("limit", "Entries per page", DEFAULT_PAGE_SIZE, 1, MAX_PAGE_SIZE),
                                      query_param("after_id", "Return entries after this entry id "
                                                  "(next_after_id from the previous page)", 3, 0))))
    async def wallet_entries(wallet_id: str, request: Request):
        limit = query_int(request, "limit", DEFAULT_PAGE_SIZE)
        after_id = query_int(request, "after_id", None)
        return await with_service(lambda s: s.list_entries(wallet_id, limit, after_id))

    @app.get("/transactions/{transaction_id}", tags=["history"],
             summary="A transaction, its entries and its reversal link (FR-4.7)",
             openapi_extra=doc(ok=(200, ex.TRANSACTION), errors=("VALIDATION_ERROR", "TRANSACTION_NOT_FOUND")))
    async def get_transaction(transaction_id: str):
        return await with_service(lambda s: s.get_transaction(transaction_id))

    @app.post("/transactions/{transaction_id}/reversal", status_code=201, tags=["admin"],
              summary="Reverse a transaction; needs X-Admin-Key and Idempotency-Key (FR-4.2, FR-4.3)",
              openapi_extra=doc(request={"reason": "entered twice"}, ok=(201, ex.REVERSAL), keyed=True, admin=True,
                                errors=("VALIDATION_ERROR", "IDEMPOTENCY_KEY_REQUIRED", "UNAUTHORIZED",
                                        "TRANSACTION_NOT_FOUND", "ALREADY_REVERSED", "IDEMPOTENCY_KEY_REUSED",
                                        "CANNOT_REVERSE_REVERSAL")))
    async def reverse(transaction_id: str, request: Request, admin_id: str = Depends(require_admin)):
        # require_admin runs first, so authentication precedes the idempotency lookup (NFR-9).
        body = await read_body(request, ("reason",))
        idem = idempotency(request, body)
        return outcome_response(await with_service(
            lambda s: s.reverse(transaction_id, body["reason"], admin_id, idem)))

    # ------------------------------------------------------------ FR-5 reconciliation

    @app.get("/admin/reconciliation", tags=["admin"],
             summary="Reconcile the whole ledger; needs X-Admin-Key (FR-5)",
             openapi_extra=doc(ok=(200, ex.RECONCILIATION), admin=True, errors=("UNAUTHORIZED",)))
    async def reconciliation(_admin_id: str = Depends(require_admin)):
        def run():
            conn = connect(path)
            try:
                return reconcile(conn)
            finally:
                conn.close()
        return await run_in_threadpool(run)

    return app

