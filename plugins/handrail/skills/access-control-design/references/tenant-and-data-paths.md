# Tenant predicate on every data path

Last verified: 2026-12-14

Use when the change reads or writes tenant-scoped data. The question per path: where exactly is the tenant term
added, and what happens when tenant context is missing? The answer goes in the "Data paths" table of the output.

Contents: 1. Path checklist. 2. Postgres row-level security. 3. Cache, idempotency, locks, storage. 4. Jobs and
asynchronous work. 5. Tests per path. Sources. Not verified.

## 1. Path checklist

| Path | Where the tenant term goes | Common miss |
|---|---|---|
| ORM query through a repository or relation | scoped relation or repository method that requires a tenant argument | a "global filter" is assumed to cover everything |
| Get, update, delete by id | a `WHERE` on both the id and `tenant_id`, then an object-level policy call | tenant check on list only |
| Raw SQL, query builder, Core statements | explicit predicate in the statement; review each one | ORM-level filters do not apply to these |
| Bulk update or delete | predicate in the bulk statement itself | bulk APIs that skip model callbacks and filters |
| Export, report, CSV, analytics view | predicate in the source query; export file stored under the tenant | exports built from a cross-tenant warehouse table |
| Search or vector index | tenant field in every document and a mandatory filter in every query, or one index per tenant (per-user document permissions in LLM retrieval: see the llm-feature-security skill) | filter added in the UI layer only |
| Joins | predicate on the driving table and on joined tenant tables when they can diverge | a join that pulls a row from another tenant through a shared foreign key |
| Admin or support tooling | explicit cross-tenant role, audited, separate from the normal path | support code reusing the normal path with the filter removed |

Fail closed: when the tenant context is absent, the code raises or returns nothing; it never falls back to an unscoped
query. Within the tenant, object-level checks still run, because two users of the same tenant can have different
rights.

## 2. Postgres row-level security

If RLS is part of the design, all of these hold, and each is a line in the review:

- RLS enabled and forced on the table, so policies also apply to the table owner.
- The request-path database role is neither a superuser nor a role with `BYPASSRLS`; both bypass every policy.
- The tenant is set per transaction (`SET LOCAL`, or the setting function with its transaction-local flag), not per
  session, because a pooled connection carries session state to the next request.
- With RLS enabled and no policy, PostgreSQL denies every row; that is safe but an outage if enabled early.
- No code path catches a policy failure and retries unscoped.
- Unique, primary-key and foreign-key checks bypass RLS: a globally unique email or slug reveals whether the value
  exists in another tenant. Scope unique constraints by tenant (`UNIQUE (tenant_id, email)`) or accept the existence
  leak in writing. `TRUNCATE` is not filtered by RLS.
- Views apply the view owner's policies by default; views over tenant tables set the `security_invoker` option to
  true. A security-definer function can reach rows the caller cannot, so one that returns tenant rows carries its
  own predicate.
- Schema changes classify each new table; a test fails when a tenant-owned table has RLS disabled or no policy, and
  when the request role is a superuser or has `BYPASSRLS` (OWASP Multi-Tenant cheat sheet). Adding the policy in the
  same migration as the table is a derived recommendation.
- Enable or force RLS only after the code that sets the tenant on every request path is deployed and the policies
  exist; the staged rollout of that migration is schema-change-safety's subject, if available.

Changing policies on a shared database is a migration the user runs, not an agent action.

## 3. Cache, idempotency, locks, storage

- Cache keys include the tenant (and the user when the value or its authorization varies by user).
- Idempotency and deduplication keys, retry and dead-letter state, and per-tenant ordering keys are tenant-scoped, so
  two tenants sending the same client key do not collide or read each other's stored response.
- Object storage paths end the tenant segment with a delimiter: a prefix for tenant acme that stops at the tenant
  name without a trailing delimiter also matches tenant acme-west. A key prefix is a layout, not an authorization;
  reads go through the policy point.
- Signed or pre-signed URLs are issued only after the policy check, scoped to one object and short-lived (the exact
  lifetime is the team's decision; no source fixes one).
- Quota counters are keyed by tenant.

## 4. Jobs and asynchronous work

- Classify each job as global, tenant-scoped or explicitly cross-tenant, and write the class in the job definition.
- A tenant-scoped job carries the tenant id and the acting user (or "system") in its payload, and at execution
  re-establishes context from them and re-checks that the actor still holds the right; a payload is not proof.
- Cross-tenant jobs (billing runs, migrations) use a dedicated role, write an audit event per tenant touched, and are
  not reachable from a request handler.
- Service-to-service calls and jobs carry the acting user and tenant, and the receiver re-checks them; "internal
  network" is not authorization. Webhook sender authentication belongs to change-risk-review, if available.

## 5. Tests per path

One cross-tenant test per path type that the change touches: tenant B's id through tenant A's get, update, delete,
export and bulk paths returns the not-found response and changes nothing; a job enqueued for tenant A cannot read
tenant B's rows; the same cache and idempotency key from two tenants yields two entries; a storage read with a
neighbouring tenant prefix is denied; with RLS, a query with no tenant set raises an error or returns zero rows,
whichever the policy chose, and never returns another tenant's rows. Test both an unset setting and an empty string,
since a pooled connection may still hold an empty value from an earlier transaction.

## Sources

- OWASP Multi-Tenant Application Security Cheat Sheet (RLS force and bypass roles, per-transaction tenant setting,
  pooled connections, cache and idempotency scoping, storage prefix delimiter, asynchronous work classification, ORM
  filters missing raw SQL, 404 for other tenants):
  https://cheatsheetseries.owasp.org/cheatsheets/Multi_Tenant_Security_Cheat_Sheet.html
- OWASP ASVS 5.0.0, V8 Authorization, requirement 8.4.1 (cross-tenant controls):
  https://github.com/OWASP/ASVS/blob/master/5.0/en/0x17-V8-Authorization.md
- OWASP Authorization Cheat Sheet (static resources and storage inside the policy):
  https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html
- PostgreSQL 19 documentation, Row Security Policies (bypass roles, FORCE, default deny, constraint checks and
  TRUNCATE bypass RLS, security-definer functions): https://www.postgresql.org/docs/current/ddl-rowsecurity.html
- PostgreSQL 19 documentation, CREATE VIEW (`security_invoker`, view owner's policies by default):
  https://www.postgresql.org/docs/current/sql-createview.html

## Not verified

- A recommended lifetime for signed storage URLs; no primary source read sets one.
- The join and search-index rows of the path checklist are derived from the general predicate rule, not quoted from
  a source.
- RLS behavior of engines other than PostgreSQL, and of specific ORM tenant plugins; check their documentation.
- Adding a tenant table's policy in the same migration as the table, and the RLS rollout order in section 2, are
  derived recommendations; the OWASP cheat sheet asks only that schema changes classify tables and that tests fail
  on a missing policy.
- The empty-string tenant setting on a pooled connection is derived from the per-transaction setting rule; no source
  read names it.
- The PostgreSQL version that introduced `security_invoker` (the current page covers 15 onward); check the release
  notes before citing a version.
