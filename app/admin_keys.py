"""Administrator key tool (SRS v1.1 NFR-9, NFR-9a).

Run on the server machine, with LEDGER_DB_PATH set or --db given:

    python -m app.admin_keys create --name "Vishudha"   # prints the key once
    python -m app.admin_keys list                       # ids, names, status; never keys
    python -m app.admin_keys revoke <admin-id>

Only the SHA-256 hash of a key is stored. The key itself is printed once,
when it is created, and cannot be shown again. Keep it out of chats, notes
and commits (C-6, NFR-10).
"""

from __future__ import annotations

import argparse
import hashlib
import os
import secrets
import sys
import uuid

from app.db.connection import init_db


def create_key(conn, name: str) -> tuple[str, str]:
    if not 1 <= len(name) <= 100:
        raise ValueError("name must be 1 to 100 characters")
    admin_id, key = str(uuid.uuid4()), secrets.token_urlsafe(32)
    conn.execute("INSERT INTO admin_keys (id, name, key_hash) VALUES (?, ?, ?)",
                 (admin_id, name, hashlib.sha256(key.encode("utf-8")).hexdigest()))
    return admin_id, key


def list_keys(conn) -> list[dict]:
    rows = conn.execute("SELECT id, name, created_at, revoked_at FROM admin_keys ORDER BY created_at").fetchall()
    return [{"id": r["id"], "name": r["name"], "created_at": r["created_at"],
             "status": "revoked" if r["revoked_at"] else "active"} for r in rows]


def revoke_key(conn, admin_id: str) -> bool:
    cur = conn.execute("UPDATE admin_keys SET revoked_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now')"
                       " WHERE id = ? AND revoked_at IS NULL", (admin_id,))
    return cur.rowcount == 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m app.admin_keys", description=__doc__.splitlines()[0])
    parser.add_argument("--db", default=os.environ.get("LEDGER_DB_PATH"), help="database file (default: LEDGER_DB_PATH)")
    sub = parser.add_subparsers(dest="command", required=True)
    create = sub.add_parser("create", help="create a key and print it once")
    create.add_argument("--name", required=True)
    sub.add_parser("list", help="list key ids, names and status")
    revoke = sub.add_parser("revoke", help="revoke a key by its id")
    revoke.add_argument("admin_id")
    args = parser.parse_args(argv)

    if not args.db:
        print("Set LEDGER_DB_PATH or pass --db", file=sys.stderr)
        return 2
    conn = init_db(args.db)
    try:
        if args.command == "create":
            admin_id, key = create_key(conn, args.name)
            print(f"admin id: {admin_id}")
            print(f"admin key (shown once, store it safely): {key}")
        elif args.command == "list":
            for row in list_keys(conn):
                print(f"{row['id']}  {row['status']:7}  {row['created_at']}  {row['name']}")
        else:
            if not revoke_key(conn, args.admin_id):
                print("no active key with that id", file=sys.stderr)
                return 1
            print(f"revoked {args.admin_id}")
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
