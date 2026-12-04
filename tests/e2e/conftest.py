"""Fixtures for the end-to-end HTTP tests (TQ-3). New database per test (TQ-5)."""

import pytest

from app.db.connection import init_db
from tests.support.api import add_admin, load_app_factory


@pytest.fixture
def api_db(tmp_path, monkeypatch):
    path = tmp_path / "e2e.db"
    init_db(path).close()
    monkeypatch.setenv("LEDGER_DB_PATH", str(path))  # never the developer's database (NFR-7)
    return path


@pytest.fixture
def client(api_db):
    create_app = load_app_factory()
    from fastapi.testclient import TestClient
    with TestClient(create_app(api_db), raise_server_exceptions=False) as test_client:
        yield test_client


@pytest.fixture
def admin(api_db):
    admin_id, admin_key = add_admin(api_db)
    return {"id": admin_id, "headers": {"X-Admin-Key": admin_key}}
