# Notice

Engineering Playbook is released under the MIT License (see `LICENSE`).

Parts of this package are derived from the following MIT-licensed projects. Their copyright notices and license texts are preserved in this repository.

| Upstream | Author | License text | Used for |
|---|---|---|---|
| [obra/superpowers](https://github.com/obra/superpowers) | Jesse Vincent | `LICENSE.superpowers` | Process skills: brainstorming, planning, plan execution, subagent-driven development, parallel dispatch, worktrees, branch finishing, code-review request and receipt, test-driven development, verification, skill authoring |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | Addy Osmani | `LICENSE.agent-skills` | Lifecycle skills (API design, security, performance, CI/CD, review standards, simplification, documentation, shipping, and others), the `references/` library and the `agents/` personas |

## Changes

The material was edited for neutrality and consistency: tool- and vendor-specific wording was generalized, cross-references were renamed to the `engineering-playbook:` namespace, overlapping skills were merged (notably `systematic-debugging`), optional components with network access were removed, and new skills were written from scratch:

- `using-engineering-playbook`
- `incident-response-postmortem`
- `dependency-and-supply-chain-audit`
- `safe-database-migrations`
- `threat-modeling`
- `release-and-changelog`

Thanks to the upstream authors for publishing their work under permissive terms.
