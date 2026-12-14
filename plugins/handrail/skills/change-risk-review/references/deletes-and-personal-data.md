# Computed destructive targets and personal data flows

Last verified: 2026-12-14

Read when a change deletes, moves, truncates or overwrites something whose target is computed (a path, a storage
prefix, a bulk query) outside a migration or backfill (schema-change-safety covers those, if available), or when it
stores personal data in a new field or sends it to a new destination.

## 1. Computed destructive targets

Before the operation runs, all three hold, checked after resolving symlinks:

| Check | How | Red flag |
|---|---|---|
| Under an allowlisted root | Canonicalize, then compare path components (not string prefixes) against a fixed root from code or validated config | A string-prefix check on raw paths (a sibling folder named like the root plus a suffix passes) |
| At least one level below the root | Refuse a target equal to the root or any ancestor of it | An empty name turning the joined target into the root itself |
| Ownership evidence read first | The expected owner comes from authenticated state (database row, job record), read before the operation and before any teardown that removes that evidence | A marker file inside the tree as proof (anything that can write there can write the marker) |

On refusal, log the rejected target and stop. Falling back to a broader default path is the failure these checks
prevent.

Storage and databases follow the same shape:
- Object storage: delete by exact key or by a prefix that includes an owner id and ends with a delimiter; refuse an
  empty or root prefix.
- Bulk SQL or API deletes: the filter comes from parameters, never from string-built conditions; run a count with the
  same filter first and refuse when it exceeds an expected bound; refuse an empty filter.
- Prefer soft delete or a recoverable trash for user-facing deletes, with a scheduled hard delete.

Known limits to state in the review: resolve-then-operate-by-name is a race in which a process that can write to the
tree can swap an ancestor for a symlink between check and use. Hold the target by a descriptor and use no-follow
operations where the runtime offers them, or guarantee the tree cannot be written by untrusted processes.

Tests to name: "refuses target equal to root", "refuses symlink escaping root", "refuses unowned target",
"empty input deletes nothing", "bulk delete over the bound is refused".

## 2. Personal data flows

| Step | Decide | Red flag |
|---|---|---|
| Classify each new field | non-personal, personal, or sensitive (health, finance, precise location, biometrics, government ids, data about minors) | Field added with no class in the PR |
| Purpose | One sentence on why it is stored; no purpose means do not store | "Might be useful later" |
| Retention | A TTL and a deletion path that reaches primary store, replicas, caches, search indexes, analytics copies and exports; state how backups age out | Account deletion that only flips a flag |
| New destination (vendor, analytics, ad network, error tracker, LLM provider, log sink) | Treat it as sharing: check the team's data processing agreement and consent rules with the data owner; send the minimum fields | Whole user object sent "for context" |
| Logs and telemetry | Keep out session ids, access tokens, passwords, sensitive personal data, payment data, connection strings, URL userinfo and sensitive query values; mask or hash at the sink; names, emails and phone numbers need special handling | Request or response bodies logged whole; error tracker capturing form fields |
| Access | Who can read the new field is an authorization question (see access-control-design if available) | |

Tests to name: "export includes the new field", "delete removes the user from the index and cache", "log capture of
the new flow contains no field of class sensitive".

## Sources

- CWE-22 Path Traversal, rank 6 in the 2025 CWE Top 25: https://cwe.mitre.org/top25/archive/2025/2025_cwe_top25.html
- CWE-59 Improper Link Resolution Before File Access (CWE 5.0, 2026-10-28): https://cwe.mitre.org/data/definitions/59.html
- CWE-532 Insertion of Sensitive Information into Log File (CWE 5.0, 2026-10-28): https://cwe.mitre.org/data/definitions/532.html
- OWASP Logging Cheat Sheet (data to exclude, mask or hash): https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html

## Not verified

- Runtime-specific APIs for descriptor-based and no-follow file operations; check the runtime's documentation.
- Data-protection law details (GDPR, CCPA, LGPD and others) for retention, consent and data-subject rights; ask the
  team's legal or privacy owner.
- The count-bound and soft-delete practices, the three destructive-target checks and the sensitivity classes above
  are derived engineering rules, not statements read in the sources. Legal categories differ (GDPR special categories,
  CCPA sensitive personal information; GDPR special categories do not include financial data, for example); the
  team's privacy owner decides the legal class.
