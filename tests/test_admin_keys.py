"""Administrator keys in the repository and the key tool, without HTTP (NFR-9, NFR-9a, NFR-16)."""

import ast
from pathlib import Path

from app.admin_keys import create_key, key_hash, list_keys, revoke_key
from app.ledger.repository import LedgerRepository

APP = Path(__file__).resolve().parent.parent / "app"
SQL_MODULES = {APP / "ledger" / "repository.py", APP / "db" / "connection.py"}
SQL_CALLS = {"execute", "executemany", "executescript"}


def test_a_created_key_is_found_by_its_hash_only(conn):
    admin_id, key = create_key(conn, "Gourav")
    repo = LedgerRepository(conn)
    assert repo.active_admin_id(key_hash(key)) == admin_id
    assert repo.active_admin_id(key_hash(key + "x")) is None
    stored = conn.execute("SELECT key_hash FROM admin_keys WHERE id = ?", (admin_id,)).fetchone()[0]
    assert stored == key_hash(key) and key not in stored  # the key itself is never stored (NFR-9a)


def test_a_revoked_key_is_no_longer_active(conn):
    admin_id, key = create_key(conn, "Gourav")
    assert revoke_key(conn, admin_id) is True
    repo = LedgerRepository(conn)
    assert repo.active_admin_id(key_hash(key)) is None
    assert repo.admin_exists(admin_id) is False
    assert revoke_key(conn, admin_id) is False  # already revoked


def test_listing_shows_status_and_never_a_key(conn):
    active_id, active_key = create_key(conn, "Asha")
    revoked_id, _ = create_key(conn, "Ravi")
    revoke_key(conn, revoked_id)
    listing = {row["id"]: row for row in list_keys(conn)}
    assert listing[active_id]["status"] == "active"
    assert listing[revoked_id]["status"] == "revoked"
    assert all(active_key not in str(row.values()) for row in listing.values())  # NFR-10


def test_ping_reads_the_database(conn):
    LedgerRepository(conn).ping()  # raises sqlite3.Error if the database is unreadable


def test_no_sql_outside_the_repository_and_connection_modules():
    """NFR-16: routes, the key tool and the service issue no SQL themselves."""
    offenders = []
    for path in sorted(APP.rglob("*.py")):
        if path in SQL_MODULES:
            continue
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr in SQL_CALLS):
                offenders.append(f"{path.relative_to(APP.parent)}:{node.lineno}")
    assert offenders == [], f"SQL outside the repository layer: {offenders}"
