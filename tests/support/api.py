"""The one place that knows how to build the API under test.

The factory name agreed with the API owner goes here: `create_app(db_path)`
in `app.api`. Until that module exists, HTTP tests are reported as skipped.
Any other import error is a real failure and is raised.
"""

import hashlib
import importlib
import secrets
import uuid

import pytest

from app.db.connection import connect

APP_MODULE = "app.api"
APP_FACTORY = "create_app"


def load_app_factory():
    try:
        module = importlib.import_module(APP_MODULE)
    except ModuleNotFoundError as err:
        if err.name != APP_MODULE:
            raise
        pytest.skip(f"API not merged yet: {APP_MODULE}.{APP_FACTORY} does not exist")
    return getattr(module, APP_FACTORY)


def add_admin(db_path, name="e2e-admin"):
    """Register a new administrator key; return (admin_id, key) (NFR-9).

    Only the SHA-256 hash is stored. The key exists for one test run.
    """
    admin_id, admin_key = str(uuid.uuid4()), secrets.token_urlsafe(32)
    conn = connect(db_path)
    try:
        conn.execute("INSERT INTO admin_keys (id, name, key_hash) VALUES (?, ?, ?)",
                     (admin_id, name, hashlib.sha256(admin_key.encode()).hexdigest()))
    finally:
        conn.close()
    return admin_id, admin_key


def revoke_admin(db_path, admin_id):
    conn = connect(db_path)
    try:
        conn.execute("UPDATE admin_keys SET revoked_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now')"
                     " WHERE id = ?", (admin_id,))
    finally:
        conn.close()
