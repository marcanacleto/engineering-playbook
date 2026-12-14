# Handrail

Skills for the security and data mistakes coding agents make while writing code: authorization and tenant isolation,
LLM and agent features, external trust boundaries, dependency intake, live schema changes, and the evidence that proves
work is done.

Portuguese version: [README.pt-BR.md](README.pt-BR.md).

Handrail 2.0.0 replaces the 40-skill `engineering-playbook` 1.0.0 pack. Most of those skills covered the everyday
development loop (planning, review, worktrees, parallel agents), which coding agents now ship natively; 2.0.0 keeps
six dense skills that act while code is written, where a mistake leaks data, breaks a boundary or reaches the supply
chain. It complements, and does not replace, built-in security review and scanning tools. See
[CHANGELOG.md](CHANGELOG.md) for where each old skill went.

## Install

```
/plugin install handrail --marketplace marcanacleto/engineering-playbook
```

On Claude Code versions before 2.1.275, use two steps:

```
/plugin marketplace add marcanacleto/engineering-playbook
/plugin install handrail@handrail
```

The plugin lives in [`plugins/handrail/`](plugins/handrail/); its [README](plugins/handrail/README.md) lists the six
skills with examples.

## Design rules

- Markdown only: no scripts, hooks, MCP servers, network calls or telemetry.
- Each `SKILL.md` stays under 150 lines; dated facts live in `references/` with a verification date, primary sources and
  a "Not verified" section.
- The agent asks before production writes, production queries, credentials and destructive operations.
- Native agent features are suggested to the user, never re-implemented.

## Repository

| Path | Contents |
|---|---|
| `plugins/handrail/` | the plugin (manifest, icon, skills, README, licenses, notice) |
| `.claude-plugin/marketplace.json` | single-plugin marketplace |
| `tests/` | structure and policy tests, run in CI |
| `PRIVACY.md`, `SECURITY.md`, `CHANGELOG.md` | privacy policy, vulnerability reporting, release notes |

## Contributing

Run `python -m unittest discover -s tests -v` before opening a PR. New skills must cover a security or data mistake that
is costly to get wrong, must not duplicate a built-in agent feature, and must not reuse a name from another listed plugin.

## License and credits

MIT, see `LICENSE`. Earlier versions were derived in part from obra/superpowers and addyosmani/agent-skills (both MIT);
see [`plugins/handrail/NOTICE.md`](plugins/handrail/NOTICE.md).
