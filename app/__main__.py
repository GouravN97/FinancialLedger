"""Start the ledger server:  python -m app

Needs LEDGER_DB_PATH. Listens on 127.0.0.1:8000 by default (NFR-14); set
LEDGER_HOST / LEDGER_PORT to change that explicitly.
"""

import os
import sys

import uvicorn

from app.api import create_app


def main() -> int:
    if not os.environ.get("LEDGER_DB_PATH"):
        print("Set LEDGER_DB_PATH to the database file before starting the server.", file=sys.stderr)
        return 2
    uvicorn.run(create_app(), host=os.environ.get("LEDGER_HOST", "127.0.0.1"),
                port=int(os.environ.get("LEDGER_PORT", "8000")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
