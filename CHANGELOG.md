# Changelog

## 2.0.0 (2026-12-10)

Renamed from `engineering-playbook` to **Handrail** and rewritten from 40 skills to 6.

- The plugin moved to `plugins/handrail/`; the marketplace is now named `handrail`. Reinstall with
  `/plugin marketplace add marcanacleto/engineering-playbook` and `/plugin install handrail@handrail`, then remove the
  old `engineering-playbook` plugin.
- New skills: `schema-change-safety`, `dependency-intake`, `release-and-rollout`, `incident-command`,
  `change-risk-review`, `evidence-for-done`.
- Removed all scripts, the shared `references/` and `agents/` folders, the router skill and the root `plugin.json`.
- Added privacy policy, security policy, listing icon and structure tests.

### Where the 1.0.0 skills went

| 1.0.0 skill | 2.0.0 |
|---|---|
| `safe-database-migrations` | `schema-change-safety` |
| `dependency-and-supply-chain-audit` | `dependency-intake` |
| `release-and-changelog`, `shipping-and-launch`, `deprecation-and-migration`, `git-workflow-and-versioning` (versioning parts), `ci-cd-and-automation` (release gates) | `release-and-rollout` |
| `incident-response-postmortem`, `observability-and-instrumentation` (alert and signal parts) | `incident-command` |
| `threat-modeling`, `security-and-hardening`, `api-and-interface-design`, `spec-driven-development`, `interview-me`, `documentation-and-adrs` (decision records) | `change-risk-review` (for risky changes only) |
| `verification-before-completion`, `systematic-debugging`, `test-driven-development`, `performance-optimization` (measurement), `doubt-driven-development`, `constraint-driven-development` | `evidence-for-done` |
| `requesting-code-review`, `receiving-code-review`, `code-review-and-quality`, `code-simplification` | removed: use your agent's built-in review and simplify commands |
| `writing-plans`, `executing-plans`, `brainstorming`, `idea-refine` | removed: use your agent's plan mode |
| `using-git-worktrees`, `dispatching-parallel-agents`, `subagent-driven-development`, `finishing-a-development-branch` | removed: built-in worktrees, subagents and PR tooling |
| `context-engineering`, `writing-skills`, `incremental-implementation`, `source-driven-development` | removed: covered natively or by general guidance |
| `frontend-ui-engineering`, `browser-testing-with-devtools` | removed: out of scope |
| `using-engineering-playbook` (router) | removed: skills now trigger from their own descriptions |

Quality impact: not measured.

## 1.0.0 (2026-11-09)

Initial release as `engineering-playbook`: 40 skills derived in part from obra/superpowers and addyosmani/agent-skills,
with 6 original skills.
