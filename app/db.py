"""SQLite connection layer.

Per ADR-001 (.sage-context/adr-001-storage-layer.md), the storage layer must:
1. Use WAL mode for concurrent reads while a writer holds the lock.
2. Set `synchronous=NORMAL` (acceptable for our durability tier).
3. Always go through `with get_conn()` — no module-level connections.
"""
from __future__ import annotations
import contextlib
import os
import sqlite3
from pathlib import Path
from typing import Iterator

DB_PATH = Path(os.getenv("TASKCANVAS_DB", "taskcanvas.db"))


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


@contextlib.contextmanager
def get_conn() -> Iterator[sqlite3.Connection]:
    conn = _connect()
    try:
        yield conn
    finally:
        conn.close()


SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT    NOT NULL,
    status      TEXT    NOT NULL DEFAULT 'todo',
    created_at  TEXT    NOT NULL DEFAULT (datetime('now'))
);
"""


def init_db() -> None:
    with get_conn() as c:
        for stmt in SCHEMA.strip().split(";"):
            if stmt.strip():
                c.execute(stmt)
