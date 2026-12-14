---
name: schema-change-safety
description: "Schema change or migration on a live database, zero-downtime: ALTER TABLE, add, drop or rename a column, change a column type, add an index or constraint, backfill, ORM or SQL migration file. Plans expand/contract deploys and rollback per stage. Not for an outage in progress, moving data between engines, new schema design, dev-only, greenfield or maintenance-window databases, or writing queries."
license: MIT
metadata:
  version: "2.0.5"
---

# Schema change safety

**Core rule: every pair of adjacent app versions has to work against every intermediate schema.** Code and schema
ship at different moments, and during a rollout old and new instances run side by side. A change is safe when no
deploy needs the schema and the code to switch atomically.

Out of scope, and say so: an outage in progress (a migration holding a lock while production is down belongs to
incident response), moving data between engines or systems, a greenfield or dev-only database, an embedded
single-user database, or a single-instance app with an accepted maintenance window. For the last three, a plain
migration plus a backup is enough; recommend that instead.

## Agent guardrail

- Write the statements, timeouts and plan; run them only against a local or disposable database. Shared, staging and
  production databases are run by the user, because a migration there affects other people and the contract step
  cannot be undone without a restore.
- Before running any migrate command, resolve which database its connection points to (env file, config, CLI flag)
  and state it. If it is not clearly local or disposable, hand the command to the user.
- Querying production (even read-only, even "just a count") needs the user's explicit approval for that query. Return
  aggregates only (counts, null counts, min/max keys, checksums), never row contents, which may hold personal data.
- Do not dump or restore production data yourself; a production-sized copy is made and run by the user.
- Do not ask for, paste or type database passwords, connection strings with secrets or cloud tokens. The user runs
  anything that needs them.
- Stop and ask before any one-way step: DROP, TRUNCATE, DELETE or UPDATE without a key range, a type narrowing, a
  down migration that discards data, ORM reset or push commands that accept data loss (even locally, if the database
  holds data the user cares about), or destructive git operations on migration history.
- Do not edit a migration file that has been applied outside your machine; add a new migration instead, because the
  databases that ran it keep the old version and their history or checksums drift.

## Procedure

1. **Classify the change** with the table below. Name the engine and version; behavior differs by engine and release.
   Read [references/engine-notes.md](references/engine-notes.md) when writing statements for PostgreSQL, MySQL,
   SQLite or an ORM generator, or when unsure whether an operation locks, scans or rewrites. If the engine or version
   is unknown, ask rather than assume PostgreSQL.
2. **Find every reader and writer** of the affected object: app code, raw SQL, views, triggers, reports, ETL, other
   services, ORM column caches. Search the repo; ask the user about consumers outside it. An unknown reader turns a
   contract step into an outage.
3. **Split into deploys** (expand, dual-write, backfill, switch reads, stop writing old, contract). Order: schema
   change that adds first, then code that uses it; code that stops using an object first, then the schema change that
   removes it.
4. **Write each statement with its lock cost**: which lock, whether it rewrites or scans the table, and how long it
   would take at production size. Wrap risky DDL in a short lock timeout and a statement timeout set for that session
   only. On a lock timeout, retry later with backoff rather than raising the timeout: while DDL waits, other queries
   may pile up behind it (documented for MySQL metadata locks; plan for the same hazard on other engines).
5. **Design the backfill** (below) separately from the DDL.
6. **Fill the plan template**, with a verification query and expected result per deploy.
7. **Test locally**: run up on a local database with synthetic or masked data at the row count the user gives (ask
   for it; do not query production for it) and time it. Run old code against the new schema and new code against the
   old one; for an index, compare the query plan before and after.
8. **Stop before the contract step** and hand it to the user with the preconditions listed.

## Change recipes

| Change | Safe sequence |
|---|---|
| Add column | Add nullable or with a constant default. Backfill. Add NOT NULL last, through a constraint validated separately where the engine allows it |
| Rename column or table | Add new, dual-write, backfill, switch reads, stop writing old, drop old later. A rename in place breaks whichever version still uses the old name |
| Change type | New column of the new type, then the rename sequence. Widening may be metadata-only on some engines; check before assuming |
| Drop column or table | Stop reads and writes in code, deploy, let a release soak, then drop. ORMs that cache columns need an ignore step first |
| Add index | Online or concurrent build where supported. Capture the plan of the target query before and after; an index that did not change the plan is a revert, since every index taxes every write |
| Add foreign key or check | Add it unvalidated first so new writes are checked, clean the existing violating rows, then validate in a separate statement |
| Add unique | Stop new duplicates in app code, dedupe, build the index online, then attach it as the constraint |
| Enum or lookup value | Add the value and deploy readers that accept it before any writer emits it. Removing a value is a one-way step: stop all writers and readers of it first; some engines have no in-place removal |
| Split or merge tables | Full expand/contract with dual-write; verify row parity before switching reads |

## Backfill rules

- Outside the DDL transaction, in batches by key range (not OFFSET), each batch its own short transaction.
- Idempotent (`WHERE new_col IS NULL` or equivalent) and resumable from the last key; log progress.
- Throttled, and paused when replica lag or lock waits rise above a stated limit.
- Writes during the backfill are covered by dual-write, or the backfill re-checks rows changed since it started.
- Validate with counts, null counts, spot samples and an aggregate checksum comparing old and new representation.

## Rollback by stage

| Stage | Rollback | Reversible |
|---|---|---|
| Expand | Drop the new object, with user approval like any DROP; safe only before backfill or dual-write fill it | Yes |
| Dual-write | Redeploy the previous code; old column is still complete | Yes |
| Backfill | Stop the job; the new column is not yet read | Yes |
| Switch reads | Redeploy previous code; holds only while the new code still dual-writes | Yes |
| Stop writing old | Previous code would read a stale column; needs a reverse backfill of rows written since the stop, or roll forward | Not by redeploy alone |
| Contract | None without restore | One-way |

Contract preconditions: a backup whose restore was tested recently, explicit user approval, and confirmation that no
report, ETL job, replica consumer or other service still reads the object. A "down" migration is not a rollback plan
when it recreates an empty column; state that instead of shipping one.

## Pitfalls

- ORM autogeneration turning a rename into drop plus add, which silently loses the data. Read generated SQL.
- `SELECT *` or a cached column list in running instances breaks when a column disappears or reorders.
- A new column with a volatile default, a stored generated column, an identity column or a constrained domain type,
  all of which rewrite the whole table in PostgreSQL.
- An online index build that fails and leaves an invalid index which still costs every write.
- DDL waiting on a long transaction while new queries may queue behind it (documented for MySQL; plan for it elsewhere).
- Several DDL statements in one transaction holding the strictest lock for the whole duration.
- NOT NULL or a constraint added in one step, scanning a large table under an exclusive lock.
- A backfill as one UPDATE: long lock, bloat, replica lag, and no way to resume.
- Contract shipped in the same deploy as the code that stops using the object.
- Migration timed only on an empty or tiny database.

## Output template

```
Change: (what and why)   Engine/version: (fill in)   Table size: (rows, GB, or unknown)
Readers/writers found: (list)   Unknown consumers asked about: (yes/no)   Target database checked: (which)

| # | Deploy | Schema state | App version | Statements (lock, rewrite?) | Reversible | Rollback | Verify query | Expected |
|---|--------|--------------|-------------|-----------------------------|------------|----------|--------------|----------|

Session timeouts: lock (ms), statement (ms)
Backfill: batch size (n), key (col), throttle (rule), resume (how), validation (checks)
Stop point: step (number) is one-way. Needs: tested restore, approval, consumer check.
Open questions: (fill in)
```

## Evidence

Report, per step that was actually run: the statement, the database it ran on (local, data source, row count), the
output, the measured duration and the lock behavior observed. Say "not run" for anything only planned. Plan changes
and claims about lock levels cite the engine documentation for the stated version.

If your agent is Claude Code: suggest the user approve the deploy plan in plan mode and run its built-in code review
on the migration diff, with the Make-it-stick rules in the team review rules file (verified 2026-12-10).

## Make it stick

Offer the user these rules to put in their own review rules file or a goal condition. Write a file only if the user
asks for it at that moment. Do not change the agent configuration, instruction files or memory to enforce these.

- A migration that drops or renames a column in the same deploy that stops using it is Critical.
- A backfill inside the DDL migration, or without batching and resume, is Critical.
- DDL on a large table without a session lock timeout is a finding.
- A new index without a before and after query plan in the PR is a finding.
- An edit to a migration file that was already applied to a shared database is Critical; add a new migration instead.
- Goal condition idea: "the migration plan table has a verify query and rollback for every row, and the contract
  step is marked one-way."
- End-of-turn check idea (described, not provided): flag a turn that added a migration file containing DROP or a
  type change without a plan table in the conversation. Keeping DROP in a separate PR is a CI rule, not an automation.
