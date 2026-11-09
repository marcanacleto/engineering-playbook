# Engineering Playbook

A complete, agent-agnostic set of engineering skills. Each skill is a small, self-contained `SKILL.md` that tells an AI coding agent (or a human) exactly how to run one stage of professional software delivery: clarify, design, plan, build test-first, debug, review, secure, release and operate.

- **40 skills**, one router (`using-engineering-playbook`), shared `references/` and review `agents/`.
- **Process discipline**: iron laws, red-flag tables, rationalization counters and exit checklists.
- **No telemetry, no network code, no vendor lock-in.**

## Skills by stage

| Stage | Skills |
|---|---|
| Clarify and design | `interview-me`, `idea-refine`, `brainstorming`, `spec-driven-development`, `threat-modeling`, `api-and-interface-design` |
| Plan and isolate | `writing-plans`, `using-git-worktrees`, `context-engineering`, `constraint-driven-development` |
| Build | `test-driven-development`, `incremental-implementation`, `source-driven-development`, `frontend-ui-engineering`, `executing-plans`, `subagent-driven-development`, `dispatching-parallel-agents` |
| Debug and verify | `systematic-debugging`, `verification-before-completion`, `browser-testing-with-devtools`, `doubt-driven-development` |
| Review and improve | `code-review-and-quality`, `requesting-code-review`, `receiving-code-review`, `code-simplification`, `performance-optimization`, `security-and-hardening` |
| Change safely | `safe-database-migrations`, `dependency-and-supply-chain-audit`, `deprecation-and-migration`, `git-workflow-and-versioning` |
| Ship and operate | `ci-cd-and-automation`, `release-and-changelog`, `shipping-and-launch`, `finishing-a-development-branch`, `observability-and-instrumentation`, `incident-response-postmortem` |
| Document and extend | `documentation-and-adrs`, `writing-skills`, `using-engineering-playbook` |

Start with `using-engineering-playbook`: it maps any situation to the right skill.

## Install

Skills are plain folders. Copy `skills/` (and `references/`, which many skills link to) into your agent's skills directory, or point your tool at this repository.

```bash
git clone https://github.com/marcanacleto/engineering-playbook.git
```

Keep the layout intact (`skills/<name>/SKILL.md` and a sibling `references/` at the repository root), because skills link to `../../references/*.md`.

Plugin-aware tools can install straight from the repository using the manifests provided (`plugin.json`, plus a hidden plugin-manifest directory for tools that expect that location). Skills are addressed as `engineering-playbook:<skill>`.

## Notes

- Some documents mention commands such as `/spec`, `/plan`, `/build` or `/review`. These are illustrative names for the stage; use whatever your runtime provides or follow the stage by hand.
- Subagent-based skills assume your runtime can start isolated sub-tasks. Without that, use the inline variants (`executing-plans`).

## Contributing

Use `writing-skills` to author or change a skill: write the failing scenario first, then the skill, then verify behavior changed. Keep published content in English and tool-neutral.

## License and credits

MIT, see `LICENSE`. Derived in part from [obra/superpowers](https://github.com/obra/superpowers) and [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills), both MIT; see `NOTICE.md`.
