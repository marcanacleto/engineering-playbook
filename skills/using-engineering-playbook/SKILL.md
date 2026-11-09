---
name: using-engineering-playbook
description: Use when starting any engineering task, to pick which skill applies. A router over the whole playbook, organized by lifecycle stage; check it before improvising a process.
---

# Using the Engineering Playbook

## Rule

If a skill plausibly applies to the task, load it **before** acting, including before asking clarifying questions or exploring the code. Skills encode process; skipping them is how avoidable mistakes happen. If it turns out not to apply, drop it.

User instructions (project rules files, direct requests) always outrank a skill. Process skills run before implementation skills.

## Router

| Situation | Skill |
|---|---|
| Vague idea, unclear intent | `engineering-playbook:interview-me`, then `idea-refine` |
| New feature or behavior change, design not settled | `engineering-playbook:brainstorming` |
| Requirements need to be written down | `engineering-playbook:spec-driven-development` |
| Multi-step change needs a plan | `engineering-playbook:writing-plans` |
| Executing a plan in this session | `engineering-playbook:executing-plans` |
| Executing a plan with fresh subagents per task | `engineering-playbook:subagent-driven-development` |
| 2+ independent problems | `engineering-playbook:dispatching-parallel-agents` |
| Starting isolated work | `engineering-playbook:using-git-worktrees` |
| Writing any production code | `engineering-playbook:test-driven-development`, `incremental-implementation` |
| Framework or library facts matter | `engineering-playbook:source-driven-development` |
| Bug, failing test, broken build | `engineering-playbook:systematic-debugging` |
| Production is on fire | `engineering-playbook:incident-response-postmortem` |
| Before claiming anything is done | `engineering-playbook:verification-before-completion` |
| Reviewing or requesting review | `engineering-playbook:code-review-and-quality`, `requesting-code-review` |
| Handling review feedback | `engineering-playbook:receiving-code-review` |
| Simplifying or refactoring | `engineering-playbook:code-simplification` |
| API, module or interface design | `engineering-playbook:api-and-interface-design` |
| UI work | `engineering-playbook:frontend-ui-engineering`, `browser-testing-with-devtools` |
| Schema or data changes | `engineering-playbook:safe-database-migrations` |
| Security-relevant code | `engineering-playbook:security-and-hardening`, `threat-modeling` |
| Adding or upgrading dependencies | `engineering-playbook:dependency-and-supply-chain-audit` |
| Slow code | `engineering-playbook:performance-optimization` |
| Logs, metrics, traces, alerts | `engineering-playbook:observability-and-instrumentation` |
| Commits, branches, history | `engineering-playbook:git-workflow-and-versioning` |
| CI/CD pipelines | `engineering-playbook:ci-cd-and-automation` |
| Removing or migrating legacy | `engineering-playbook:deprecation-and-migration` |
| Docs and decision records | `engineering-playbook:documentation-and-adrs` |
| Versioning, changelog, release | `engineering-playbook:release-and-changelog`, `shipping-and-launch` |
| Finishing a branch | `engineering-playbook:finishing-a-development-branch` |
| Context is bloated or the agent drifts | `engineering-playbook:context-engineering` |
| Risky autonomous run | `engineering-playbook:constraint-driven-development` |
| Want a second look at your own work | `engineering-playbook:doubt-driven-development` |
| Authoring or editing a skill | `engineering-playbook:writing-skills` |

## Typical lifecycle

```
clarify -> design -> spec -> plan -> isolate -> build (test first) -> verify
        -> review -> merge -> release -> operate (observe, respond, learn)
```

Every stage has at least one skill above. Pick the earliest stage the task has not yet cleared.

## Red flags

| Thought | Reality |
|---|---|
| "This is too small for a process" | Small tasks go through the skill quickly; they do not skip it. |
| "I need more context first" | The skill tells you how to gather it. Check first. |
| "I remember how this skill works" | Skills change. Load the current text. |
| "I'll do one thing first" | The first action sets the pattern. Route first. |

## Notes on references

Skills and reference docs mention commands such as `/spec`, `/plan`, `/build`, `/review`. They are illustrative names for the stage, not required tooling. Use whatever your agent runtime provides, or follow the stage by hand.
