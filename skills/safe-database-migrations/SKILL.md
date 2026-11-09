---
name: safe-database-migrations
description: Use when changing a database schema or migrating data in a system that stays online. Covers expand/contract, backfills, locks, rollback, and verification so deploys and migrations never have to be atomic.
---

# Safe Database Migrations

## Overview

Application code and schema deploy at different moments, and old and new versions of the code run side by side during a rollout. A migration is safe only if **every adjacent pair of versions works against every intermediate schema**. The method is **expand, migrate, contract**, in separate deploys.

## Principles

1. **Never couple a destructive schema change to the code that stops needing it.** Remove only after nothing reads or writes it.
2. **Every step is independently deployable and reversible**, or explicitly marked one-way with a backup and sign-off.
3. **Migrations are code**: reviewed, tested against realistic data volume, and run through the same pipeline everywhere.
4. **Assume the migration runs while traffic continues.** Think locks, long transactions and replication lag.

## Expand / migrate / contract

```
1. EXPAND     add the new column/table/index (nullable or defaulted, no rewrite). Old code ignores it.
2. DUAL-WRITE deploy code that writes old and new. Reads still use old.
3. BACKFILL   copy historical data in small batches. Verify counts and checksums.
4. SWITCH     deploy code that reads new (behind a flag if possible). Keep dual-write.
5. CONTRACT   after a soak period, stop writing old, then drop old column/table/index in a later release.
```

### Common changes

| Change | Safe approach |
|---|---|
| Add column | Add nullable (or with a cheap default); backfill; add `NOT NULL` last via a validated constraint |
| Rename column | Add new, dual-write, backfill, switch reads, drop old. Never `RENAME` in place with live readers |
| Change type | New column of new type, same steps as rename |
| Drop column/table | Stop all reads and writes, deploy, wait a release or more, then drop |
| Add index | Build online/concurrently where the engine supports it; check lock behavior first |
| Add foreign key / unique constraint | Add as not-validated or after cleaning data, validate separately |
| Split or merge tables | Expand/migrate/contract with dual-write; verify row parity |

Engine details differ (lock levels, online DDL, transactional DDL). Check the documentation for your database and version before assuming a statement is cheap (`engineering-playbook:source-driven-development`).

## Backfills

- Batch by primary key range; small transactions; throttle; make **idempotent and resumable**.
- Run off-peak or with a rate limit tied to replica lag.
- Keep it outside the schema migration if it is long-running.
- Validate: row counts, null counts, spot-check samples, aggregate checksums.

## Locks and timeouts

- Set a lock timeout and statement timeout so a blocked migration fails fast instead of queueing and stalling all traffic behind it.
- Avoid statements that rewrite the whole table or hold exclusive locks, unless you have measured them on production-sized data.
- Retry on lock timeout rather than raising the timeout.

## Rollback

| Stage | Rollback |
|---|---|
| Expand | Drop the new object (safe, nothing depends on it) |
| Dual-write / switch | Redeploy the previous code; old data is still current |
| Contract | **One-way.** Requires a verified backup or a copy retained for the soak period |

Before any one-way step: confirm a **restore** (not just a backup) has been tested, and that nothing else (reports, ETL, other services) still reads the object.

## Testing

- Run migrations up on a copy of production-shaped data; time them.
- Test old code against the new schema and new code against the old schema.
- Test the down/rollback path where it exists.
- Add a regression test for any data bug found.

## Red flags

- Single deploy that changes schema and code together with no overlap
- `DROP`/`RENAME` on a table or column still in use
- Backfill in the same transaction as DDL
- No lock timeout; migration waits behind a long query and blocks everything
- "We will fix forward" with no backup or restore test
- Migration never run on realistic data volume
- Down migration that silently loses data

## Exit checklist

- [ ] Every step compatible with both old and new application versions
- [ ] Locks and runtime measured on production-sized data
- [ ] Backfill idempotent, batched, verified
- [ ] Rollback plan per stage; one-way steps flagged and approved
- [ ] Restore tested before any destructive step
- [ ] Contract step scheduled as a separate, later change
