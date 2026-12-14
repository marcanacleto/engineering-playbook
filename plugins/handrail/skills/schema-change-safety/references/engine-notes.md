# Engine notes for live schema changes

Last verified: 2026-12-10

Each note is scoped to the documentation version named. Older releases often behave differently: check the page for
the version the user actually runs before relying on a note.

## PostgreSQL (version 19 docs)

Sources: https://www.postgresql.org/docs/19/sql-altertable.html ,
https://www.postgresql.org/docs/19/sql-createindex.html ,
https://www.postgresql.org/docs/19/sql-altertype.html ,
https://www.postgresql.org/docs/19/runtime-config-client.html ,
https://www.postgresql.org/docs/19/explicit-locking.html

- ALTER TABLE takes ACCESS EXCLUSIVE unless the docs name a weaker lock for that form. With several subcommands in one
  statement, the strictest lock of any of them applies. ACCESS EXCLUSIVE is the only mode that blocks plain SELECT.
- Locks are held until the transaction ends, so a transaction that bundles several DDL statements keeps the strongest
  lock until commit. Keep risky DDL in short transactions of their own.
- A waiting lock request waits indefinitely unless a deadlock is detected; set the session lock wait timeout. It
  applies to each lock acquisition attempt separately. The statement timeout caps total statement time; a lock wait
  timeout equal to or above a non-zero statement timeout has no effect. The transaction timeout ends the session
  for over-long transactions. The docs advise against setting these in the server config file because that affects
  every session; set them per session or per role.
- ADD COLUMN with a non-volatile default does not rewrite the table (the value is stored in metadata). Adding a
  column with a volatile default such as the current wall-clock time function, a stored generated column, an identity
  column, or a domain type that has constraints rewrites the whole table and its indexes. A virtual generated column
  never does.
- DROP COLUMN only hides the column; it is fast and does not reclaim space immediately.
- ALTER COLUMN TYPE normally rewrites the table and indexes. No rewrite is needed when the USING expression leaves the
  contents unchanged and the old type is binary coercible to the new one (for example text to varchar); some indexes
  may still be rebuilt.
- NOT VALID is accepted for foreign key, CHECK and not-null constraints. Adding a foreign key NOT VALID skips the scan
  of existing rows but still takes SHARE ROW EXCLUSIVE on both tables briefly. VALIDATE CONSTRAINT then takes only
  SHARE UPDATE EXCLUSIVE (plus ROW SHARE on the referenced table for a foreign key).
- SET NOT NULL skips the full scan when a valid CHECK constraint already proves the column has no nulls. Pattern: add
  `CHECK (col IS NOT NULL) NOT VALID`, validate it, set NOT NULL, then drop the check.
- CREATE INDEX CONCURRENTLY does not block inserts, updates or deletes, cannot run inside a transaction block, and on
  failure (deadlock, uniqueness violation) leaves an INVALID index that is ignored by queries but still updated on
  every write; a failed unique one still enforces uniqueness. Recover by dropping it and building again, or with
  REINDEX INDEX CONCURRENTLY. If the migration runner wraps each file in a transaction, the concurrent build needs
  that wrapper turned off for its file; check the runner's docs.
- A UNIQUE or PRIMARY KEY constraint can adopt an existing unique index (`ADD CONSTRAINT ... USING INDEX`), so the slow
  build can happen concurrently first. The index cannot be partial or on expressions, and it must be a b-tree index
  with default sort ordering. Adopting it for a primary key on nullable columns triggers a NOT NULL scan. This form is
  not supported on partitioned tables.
- ALTER TYPE ... ADD VALUE may run in a transaction block, but the new value cannot be used until that transaction
  commits. The ALTER TYPE synopsis has no form for removing an enum value.

## MySQL InnoDB (8.4 reference manual)

Sources: https://dev.mysql.com/doc/refman/8.4/en/innodb-online-ddl-operations.html ,
https://dev.mysql.com/doc/refman/8.4/en/innodb-online-ddl-performance.html ,
https://dev.mysql.com/doc/refman/8.4/en/alter-table.html

- INSTANT is the default algorithm for adding a column in 8.4; adding and dropping columns can be INSTANT, with
  restrictions (for example, not with ROW_FORMAT=COMPRESSED or a FULLTEXT index).
- Renaming a column while keeping its type and nullability can be done online, with algorithm limits: a column
  referenced from another table can be renamed only with ALGORITHM=INPLACE (INSTANT or COPY fails); a virtual column
  only with INSTANT; and a rename in the same statement as adding or dropping a virtual column only with COPY.
- Changing a column data type supports only ALGORITHM=COPY: a table rebuild that blocks concurrent DML. Exception:
  extending VARCHAR size is in place and metadata-only when the number of length bytes stays the same (within 0-255
  bytes, or from 256 bytes upward; byte length depends on the character set). Crossing from under 256 to 256 bytes or
  more, or shrinking, needs COPY.
- Adding a secondary index permits concurrent DML; FULLTEXT and SPATIAL indexes do not.
- State ALGORITHM and LOCK explicitly. An explicit ALGORITHM the operation does not support fails with an error
  (alter-table page); when the clause is omitted, MySQL falls back from INSTANT to INPLACE to COPY. A LOCK level less
  restrictive than the operation allows also fails with an error. LOCK=NONE allows queries and DML.
- Online DDL briefly needs an exclusive metadata lock at preparation and at commit, may wait for open transactions
  holding metadata locks, and a pending exclusive metadata lock blocks later transactions on the table. A long or idle
  transaction can therefore stall all traffic behind the ALTER.

## SQLite

Source: https://www.sqlite.org/lang_altertable.html

- ALTER TABLE supports RENAME TO, RENAME COLUMN, ADD COLUMN and DROP COLUMN; ALTER COLUMN SET/DROP NOT NULL arrived in
  3.53.0.
- ADD COLUMN cannot add PRIMARY KEY or UNIQUE, cannot use CURRENT_TIMESTAMP-style or parenthesized defaults, and NOT
  NULL needs a non-null default. With foreign keys enabled, a column with a REFERENCES clause must default to NULL. The
  column cannot be a stored generated column; a virtual generated column is allowed.
- Since 3.37.0, a CHECK constraint on the new column, or NOT NULL on a new generated column, is tested against existing
  rows and ADD COLUMN fails if any row violates it, so its cost grows with table size; a plain ADD COLUMN does not
  depend on row count.
- Other changes use the documented rebuild procedure: create the new table under a temporary name, copy, drop the
  old, rename the new into place, recreate indexes, triggers and views, run a foreign key check before commit, with
  foreign key enforcement turned off outside the transaction. Renaming the old table first can corrupt references.

## ORM generators

Sources: https://www.prisma.io/docs/orm/v7/prisma-migrate/workflows/customizing-migrations (Prisma ORM 7 docs) ,
https://api.rubyonrails.org/classes/ActiveRecord/ModelSchema/ClassMethods.html (served as the Rails 8.1 API on
2026-12-10)

- Prisma Migrate (ORM 7): renaming a field generates a drop of the old column and an add of the new one by default,
  which loses data. Generate the migration in create-only mode, edit the SQL, and use expand/contract for live renames.
  The same page documents expand and contract for field changes.
- Rails Active Record (8.1): add the column to the model's ignored-columns list and deploy that first, then drop the
  column, so no running instance fails on a schema it cached in memory.

## Not verified

- PostgreSQL lock queueing: that a waiting ACCESS EXCLUSIVE request blocks later ACCESS SHARE requests is widely
  reported but not stated on the explicit-locking page read on 2026-12-10. The skill treats it as a hazard to plan for.
- Which migration runners wrap each file in a transaction by default, and how each one turns that off.
- Rails behavior in releases other than 8.1, and Prisma ORM releases other than 7.
- The PostgreSQL release in which each note above first applied (for example metadata-only constant defaults, NOT
  VALID for not-null constraints). Only the version 19 docs were read.
- RENAME COLUMN lock level in PostgreSQL is inferred from the ACCESS EXCLUSIVE default, not stated for that form.
- The MySQL lock wait timeout setting as the control for metadata lock waits during online DDL: not named on the
  pages read.
- MySQL versions other than 8.4, MariaDB, and external online schema change tools.
- SQL Server ONLINE index operations and edition requirements, metadata-only NOT NULL column with default.
- Oracle, Firebird, CockroachDB, Spanner and other engines: no notes; read their docs for the stated version.
- Django migration autodetector behavior on renames and the separation of database and state operations.
- Typical safe values for lock timeout, statement timeout and batch size: workload dependent, no primary source.
