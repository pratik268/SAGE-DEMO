---
type: adr
key: ADR-001
status: accepted
service: taskcanvas
---

# ADR-001 · Storage layer

## Context

TaskCanvas is read-heavy (board rendering polls every few seconds). We chose
SQLite over Postgres for the MVP to keep the deploy story simple — one binary,
one file, zero infrastructure. Default rollback (DELETE journal) blocks readers
when the writer holds a lock; this is a problem under our access pattern.

## Decision

Every connection MUST set the following pragmas, in order, at acquire time:

```
PRAGMA journal_mode=WAL;
PRAGMA synchronous=NORMAL;
PRAGMA foreign_keys=ON;
```

- **WAL** lets readers proceed while a writer holds the lock — the reason this
  ADR exists.
- **synchronous=NORMAL** is the documented WAL pairing: durable enough for our
  tier (no financial data), faster than FULL.
- **foreign_keys=ON** is *not* the SQLite default. Cascade behavior (`ON DELETE
  CASCADE`) is silently no-op without this. Any code adding a new FK constraint
  must verify this pragma is set in the connection helper.

## Implementation

All connections go through `app/db.py::get_conn()`. Module-level
`sqlite3.connect(...)` calls are forbidden — they bypass the pragmas. PRs that
introduce a new FK should re-confirm `foreign_keys=ON` is enforced.

## Consequences

- We give up cross-process write concurrency (single-writer SQLite limit). Fine
  for our scale target (≤ 100 req/s).
- WAL produces an `<db>-wal` file alongside the main DB. Backup procedures must
  copy both or use `VACUUM INTO`.
