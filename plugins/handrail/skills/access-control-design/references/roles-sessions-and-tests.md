# Roles, sessions, on-behalf-of calls and negative tests

Last verified: 2026-12-14

Use when the change grants, changes or revokes roles, membership, ownership or tokens, when a job, service or agent
acts for a user, and when writing the negative tests.

Contents: 1. Privilege-changing endpoints. 2. Effect on live sessions. 3. On-behalf-of calls and agents. 4. Negative
test design. 5. Denials and logging. Sources. Not verified.

## 1. Privilege-changing endpoints

| Endpoint | Gate | Ceiling and invariants |
|---|---|---|
| Invite user | admin of that tenant (or the role the matrix names) | the invited role is at most the inviter's role; the tenant comes from the inviter's context, not the request |
| Change role | admin of that tenant | nobody grants above their own level; self-promotion is denied; the target user belongs to the caller's tenant |
| Remove member | admin, or the member removing themself | removing the last owner is refused (derived rule) |
| Transfer ownership | current owner, with re-confirmation | the new owner is a member of the same tenant; the old owner's rights are recomputed |
| Create API key or service token | owner of the scope | scopes at most the creator's own rights; expiry set; listed and revocable |

API5:2023 scenario 1 is the model failure: a regular user switches from the GET invite endpoint to the admin-only
POST invite endpoint, which has no function-level check, and sends role admin in the body. Test both halves: the
non-admin call to the admin method is denied, and a role above the caller's ceiling is rejected.

## 2. Effect on live sessions

ASVS 5.0.0 8.3.2 (Level 3): authorization changes apply immediately; if not (for example self-contained tokens),
controls alert on actions taken after authorization was lost and revert them, which still does not prevent data that
was read from leaking. Pick one per token type and write it in the template:

| Token type | Immediate effect | If not immediate |
|---|---|---|
| Server-side session | invalidate or refresh the user's sessions on role change, removal and logout | none needed |
| Self-contained token (JWT) carrying roles | short lifetime plus refresh that re-reads roles; or a revocation check at the policy point | state the maximum stale window; alert on and revert any action taken in it; accept that reads in the window leak |
| API key or service token | revocation list read by the policy point | none acceptable for removed users |
| Cached permission set | evict on change | cache lifetime bounded and stated |

Removal of a user from a tenant ends access to that tenant's data in every open session, socket and background job
that user started.

## 3. On-behalf-of calls and agents

ASVS 5.0.0 requirement 8.3.3 (Level 3): decisions use the originating user's permissions, not the intermediary's.
In practice:

- A job, service or AI agent acting for a user carries that user's identity and tenant, and the downstream policy
  point evaluates the user, not the caller's service account.
- When a service credential is unavoidable, the service applies the user's policy before every call and records both
  identities in the audit event.
- An LLM tool call that reads or changes data goes through the same policy point as the equivalent HTTP request, with
  the end user's identity. Model output naming an id or tenant is a selector to be checked, like any client input.
  Tool permissions, confirmation of consequential actions and prompt injection belong to LLM feature design (the
  llm-feature-security skill, if installed).

## 4. Negative test design

- Fixtures: user A1 (role R) and A2 (lower role) in tenant A; user B1 in tenant B; objects owned by each.
- One test per deny cell that matters: A2 reads, updates, deletes and exports A1's private object; B1 does the same
  to tenant A's objects by id; A2 calls each admin action; A2 invites with role admin; a removed user's still-valid
  session is refused.
- Assert the outcome and the absence of side effects: the response is the not-found or forbidden status the design
  chose, and the row, file or queue is unchanged.
- Deny-by-default test: enumerate registered routes and methods and fail if any lacks a policy entry or an explicit
  public marker.
- Passing functional tests say nothing about these cells. For proving a test fails without the check, see
  evidence-for-done, if installed.

## 5. Denials and logging

Authorization failures fail closed, are handled in one place, reveal no detail about the object, and are logged with
the verified actor and tenant (not values from the request). Repeated denials for one actor are an alert signal.

## Sources

- OWASP API Security Top 10 2023, API5:2023 Broken Function Level Authorization (deny by default, admin base
  controller, HTTP method changes, invite scenario):
  https://api-security.owasp.org/editions/2023/en/0xa5-broken-function-level-authorization
- OWASP API Security Top 10 2023, API1:2023 Broken Object Level Authorization (tests that block deployment):
  https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization
- OWASP ASVS 5.0.0, V8 Authorization, requirements 8.3.2 and 8.3.3:
  https://github.com/OWASP/ASVS/blob/master/5.0/en/0x17-V8-Authorization.md
- OWASP Authorization Cheat Sheet (fail closed, logging, testing):
  https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html
- OWASP Top 10:2025, A01 Broken Access Control (token invalidation, logging failures):
  https://top10.owasp.org/2025/A01_2025-Broken_Access_Control

## Not verified

- The grant ceiling (invited or granted role at most the caller's), transfer re-confirmation, same-tenant new owner,
  last-owner, self-promotion and API-key-scope invariants in section 1, and the route-enumeration test in section 4,
  are derived from least privilege, API5:2023 and the Authorization Cheat Sheet's deny-by-default testing advice; no
  source states them in these words.
- A maximum acceptable stale window for self-contained tokens; no primary source read sets a number.
- Whether OWASP Top 10:2025 is final or a release candidate, and its release date.
