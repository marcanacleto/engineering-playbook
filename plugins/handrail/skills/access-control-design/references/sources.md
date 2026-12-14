# Standards, identifiers and evidence

Last verified: 2026-12-14

Use when citing a standard in the output or explaining why a rule exists. Cite by identifier; read the source for the
text.

## Standards map

| Rule in the skill | Identifier | Source |
|---|---|---|
| Object-level check on every client-supplied id | API1:2023 Broken Object Level Authorization; ASVS 5.0.0 8.2.2; CWE-639 | API Top 10 2023, ASVS V8, CWE |
| Session user id equal to a parameter is not enough | API1:2023 | API Top 10 2023 |
| Random ids are defense in depth, not the control (API1:2023 lists unpredictable ids only next to the per-record check) | IDOR Prevention Cheat Sheet | OWASP Cheat Sheet Series |
| Field allowlists in and out (mass assignment, excess exposure) | API3:2023 Broken Object Property Level Authorization; ASVS 5.0.0 8.2.3; CWE-915 | API Top 10 2023, ASVS V8, CWE |
| Deny by default, one authorization module, HTTP method changes | API5:2023 Broken Function Level Authorization; ASVS 5.0.0 8.2.1 | API Top 10 2023, ASVS V8 |
| Server-side enforcement only | ASVS 5.0.0 8.3.1; CWE-862 | ASVS V8, CWE |
| Documented function, data and field rules (the ownership matrix) | ASVS 5.0.0 8.1.1, 8.1.2 | ASVS V8 |
| Revocation takes effect immediately, or actions after it are alerted on and reverted | ASVS 5.0.0 8.3.2 (Level 3) | ASVS V8 |
| On-behalf-of uses the originating user's permissions | ASVS 5.0.0 8.3.3 (Level 3) | ASVS V8 |
| Cross-tenant isolation | ASVS 5.0.0 8.4.1 | ASVS V8, Multi-Tenant Cheat Sheet |
| Check missing vs check wrong | CWE-862 Missing Authorization vs CWE-863 Incorrect Authorization | CWE |

Confirmed on 2026-12-14 against the sources below: ASVS 5.0.0 is the current stable release (published 2025-05-30), V8 runs from 8.1.1
to 8.4.2. The API Security Top 10 2023 is the current edition of that list. In the 2025 CWE Top 25, CWE-862 ranks 4,
CWE-863 17, CWE-284 19 and CWE-639 24; CWE-915 is not listed. MITRE discourages mapping findings to CWE-284; use 862 or
863. OWASP Top 10:2025 keeps A01 Broken Access Control at rank 1.

## Evidence and its limits

- Weak: no study measures whether a skill or design-time guidance reduces authorization flaws in agent-written code.
  Report "not measured" for this skill's effect.
- Weak: no primary study measures how often agents introduce missing authorization, IDOR or tenant leaks. The case for
  this skill rests on the general OWASP ranking and on review gaps, not on AI-frequency data.
- Preprint: BaxBench (arXiv 2502.11844, v3 2025-05-30) found about half of functionally correct generated backends
  exploitable; its CWE set includes 284 and 863 but not 862 or 639. Rates belong to its models and tasks only.
- Vendor research: Semgrep's post (2025-11-03) tested Claude Code v1.0.32 on Sonnet 4: 11 of 16 IDOR findings were
  true positives where no authorization existed, and 0 of 37 where checks were spread across the app or implicit in
  middleware (59 findings, 22% true positives overall, no recall). It says nothing about current versions or about
  code generation; it motivates naming the policy point and writing cross-user tests.
- Peer-reviewed (ICML 2026): SusVibes reported repo-level agent output that passed functional tests far more often
  than security tests. Passing tests are not evidence of correct authorization.

## Native detection tools (point to them, do not duplicate)

- The security-guidance plugin, in Anthropic's official marketplace, runs an end-of-turn model review of each turn's
  diff that lists authorization bypass and insecure direct object references among what it catches, plus a commit
  and push review. It does not block writes. Its model-backed reviews also load plain-language rules from
  `.claude/claude-security-guidance.md` (project), `.claude/claude-security-guidance.local.md` (project local) and
  `~/.claude/claude-security-guidance.md` (user), additive only and capped at 8 KB combined.
- /security-review reviews the branch diff against the origin default branch for risks including auth issues and
  data exposure.
- The claude-security plugin scans a repository or diff with independent verification; it needs a paid plan, API
  access or a third-party provider.

## Sources

- OWASP ASVS project page: https://asvs.owasp.org/
- ASVS 5.0.0 V8 Authorization: https://github.com/OWASP/ASVS/blob/master/5.0/en/0x17-V8-Authorization.md
- API1:2023: https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization
- API3:2023: https://api-security.owasp.org/editions/2023/en/0xa3-broken-object-property-level-authorization
- API5:2023: https://api-security.owasp.org/editions/2023/en/0xa5-broken-function-level-authorization
- OWASP Top 10:2025 A01: https://top10.owasp.org/2025/A01_2025-Broken_Access_Control
- 2025 CWE Top 25: https://cwe.mitre.org/top25/archive/2025/2025_cwe_top25.html
- CWE-639: https://cwe.mitre.org/data/definitions/639.html
- CWE-862: https://cwe.mitre.org/data/definitions/862.html
- CWE-863: https://cwe.mitre.org/data/definitions/863.html
- CWE-915: https://cwe.mitre.org/data/definitions/915.html
- OWASP IDOR Prevention Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html
- OWASP Mass Assignment Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Mass_Assignment_Cheat_Sheet.html
- BaxBench (preprint): https://arxiv.org/abs/2502.11844
- Semgrep, LLM IDOR detection (vendor): https://semgrep.dev/blog/2025/can-llms-detect-idors-understanding-the-boundaries-of-ai-reasoning
- SusVibes (ICML 2026): https://proceedings.mlr.press/v306/zhao26ax.html
- security-guidance plugin: https://code.claude.com/docs/en/security-guidance
- claude-security plugin: https://code.claude.com/docs/en/claude-security
- Commands reference (/security-review): https://code.claude.com/docs/en/commands

## Not verified

- Exact release date of the OWASP API Security Top 10 2023 (the site shows only the year).
- Whether OWASP Top 10:2025 is final or a release candidate, and its release date.
- BaxBench venue and its per-CWE rates for CWE-284 and CWE-863.
- SusVibes' breakdown for authorization weaknesses.
- Frequency of each authorization mistake in agent-generated code; no primary study found.
