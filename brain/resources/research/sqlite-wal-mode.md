---
type: research
title: SQLite write-ahead logging (WAL)
tags: [sqlite, wal, concurrency, durability]
requirements: [FR-3, FR-5, NFR-5, NFR-6]
sources:
  - https://www.sqlite.org/wal.html
author: GouravN97 (with Claude)
created: 2026-12-04
---

## Summary
SQLite normally commits through a rollback journal: it copies the old pages aside, then overwrites the database file. In WAL mode it leaves the database file alone and appends changes to a separate `-wal` file; a commit is a commit record appended to that file. Readers keep reading a consistent snapshot while a writer appends, so reads and writes do not block each other, but there is still only one writer at a time. A checkpoint later copies committed pages from the WAL back into the database file.

## Key points
- Advantages listed: usually faster, readers and writers do not block each other, more sequential I/O, fewer `fsync()` calls.
- All connections must be on the same host: the wal-index lives in shared memory, so WAL does not work over a network file system.
- Automatic checkpoint when the WAL reaches 1000 pages (about 4 MB); a long-running reader can stop checkpoints from catching up and let the WAL grow.
- The `-wal` file is part of the database while connections are open and after a crash: copying or moving the `.db` without it can lose committed transactions.
- WAL mode is persistent: once set on a database file it stays set for every connection.
- Checkpoints also run when the last connection to the database closes.
- The page reports a rare data race (found 2026-03-03) that can corrupt a WAL database when two connections write or checkpoint at the same instant; it affects SQLite 3.7.0 to 3.51.2 and is fixed in 3.51.3, with backports in 3.44.6 and 3.50.7.

## How it applies to our project
- `app/db/connection.py` sets `PRAGMA journal_mode = WAL`, so `GET /wallets`, history and reconciliation keep reading while a transfer writes (FR-3, FR-5.1).
- `LEDGER_DB_PATH` must be on a local disk, and a backup must copy the `-wal` file too or be taken with SQLite's backup API (NFR-5, NFR-6).
- Check `python -c "import sqlite3; print(sqlite3.sqlite_version)"` on each team machine against the affected range; `BEGIN IMMEDIATE` already serialises our writers, but checkpoints can still overlap.

## Related
- [[FR-3]] [[FR-5]]
- [[sqlite-transactions-and-locking]]
