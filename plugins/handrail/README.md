# Handrail

Handrail is a small set of skills for the engineering changes that are expensive or irreversible to get wrong. Each
skill gives your coding agent a short procedure, the guardrails it keeps (it asks before touching production, data or
credentials), the usual pitfalls, and an output template you can review before anything ships.

It deliberately leaves out the everyday development loop. Planning, code review, simplification, worktrees and
parallel agents are covered by built-in agent features and by other plugins; Handrail covers what happens around
them when a mistake would reach users, data or the supply chain.

## Install

```
/plugin install handrail --marketplace marcanacleto/engineering-playbook
```

On Claude Code versions before 2.1.275, use two steps:

```
/plugin marketplace add marcanacleto/engineering-playbook
/plugin install handrail@handrail
```

## Skills

| Skill | Use it when |
|---|---|
| `schema-change-safety` | changing the schema of a live database: add, drop or rename columns, types, indexes, constraints, backfills |
| `dependency-intake` | adding, upgrading or removing a package, CI action or image; triaging audit findings or a compromised package |
| `release-and-rollout` | cutting a release, choosing the version bump, writing the changelog, deprecating an API, staging a rollout |
| `incident-command` | production is down or degraded, and afterwards for the blameless postmortem |
| `change-risk-review` | before building something with a trust boundary: webhooks, payments, LLM tool calls, retries, new tenants or roles |
| `evidence-for-done` | before saying a bug is fixed or code is faster, and when re-checking delegated work |

## Examples

- **Example: renaming a column in production.** Ask "rename `users.fullname` to `display_name`, the app is live". The
  agent plans expand and contract steps across separate deploys, says which step can be rolled back and how, and asks
  before running anything against a shared database.
- **Example: a Dependabot PR.** Ask "should we merge this Renovate PR that bumps our HTTP client?". The agent checks
  that the package and version are real and healthy, reviews the lockfile diff and install scripts, and states the
  risk before you merge.
- **Example: shipping a breaking change.** Ask "prepare the 3.0 release, we removed the v1 endpoints". The agent picks
  the version bump from the public contract, drafts the changelog and deprecation notice, and proposes a staged
  rollout with rollback thresholds, leaving tag and publish for your approval.
- **Example: an outage.** Say "checkout is returning 500s since the last deploy". The agent keeps a UTC timeline,
  lists what changed, proposes the fastest reversible mitigation, and later drafts the postmortem.
- **Example: a new webhook.** Ask "add a Stripe webhook that marks orders as paid". The agent runs a short threat
  pass on the boundary, requires idempotency for retries, and names a test that proves each mitigation.
- **Example: "it's fixed".** After a bug fix, the agent shows a regression test that fails without the fix and passes
  with it, instead of only saying the bug is gone.

## How this differs

Handrail does not replace general process packs or built-in review, planning and verification commands; it works
alongside them. Where an agent offers a native feature for a step (for example a review or verify command), the skill
suggests it to you in one line instead of re-implementing it.

## Privacy and support

Handrail is Markdown only: no scripts, hooks, MCP servers, network calls or data collection. See the
[privacy policy](https://github.com/marcanacleto/engineering-playbook/blob/main/PRIVACY.md). Questions and bugs:
[GitHub issues](https://github.com/marcanacleto/engineering-playbook/issues). Security reports:
[SECURITY.md](https://github.com/marcanacleto/engineering-playbook/blob/main/SECURITY.md).

Quality impact: not measured yet.

MIT License. Credits to upstream projects in `NOTICE.md`.
