# Handrail: maintainer instructions

Portuguese version: [CLAUDE.pt-BR.md](CLAUDE.pt-BR.md). Keep both files in sync; this English file is the one Claude
Code loads.

Handrail is a public, MIT-licensed skills plugin (formerly `engineering-playbook`, 40 skills, until 1.0.0), packaged as
a single-plugin marketplace for the Anthropic plugin directory. The repository root is the marketplace; the plugin is
`plugins/handrail/`. Anything in this repository is public: never write private paths, emails, credentials or company
data in it (`tests/test_plugin_structure.py` scans for common patterns).

## Scope

Six skills for the security and data mistakes coding agents make while writing code: `access-control-design`,
`llm-feature-security`, `change-risk-review`, `dependency-intake`, `schema-change-safety`, `evidence-for-done`. They act
at design and write time. The pack does not scan finished code (`/security-review`, claude-security and
security-guidance do) and does not teach the general development loop (planning, review, simplification, worktrees,
parallel agents), which Claude Code ships natively. A new skill must pass the same bar: a costly security or data
mistake, not covered natively, not a duplicate of a listed plugin. Release and incident skills were parked on the local
branch `parked/ops-skills`. The 2026-12-09 audit and the 2026-12-14 security research that set
this scope live in `reference/audit/` (git-ignored, local only).

## Layout

```
.claude-plugin/marketplace.json        marketplace; source "./plugins/handrail"
plugins/handrail/                      THE PLUGIN: the only folder the directory reviews
  .claude-plugin/plugin.json           manifest (listing fields, "icon": "./.claude-plugin/icon.png")
  .claude-plugin/icon.png              listing icon, where the directory looks (fixed after first submission)
  README.md, LICENSE, NOTICE.md        listing README, license, upstream attribution and upstream license texts
  skills/<name>/SKILL.md               one folder per skill
  skills/<name>/references/*.md        dated, sourced facts, one level deep
tests/                                 structure tests (CI)
README.md, README.pt-BR.md             project docs, EN and PT-BR
PRIVACY.md, SECURITY.md, CHANGELOG.md  policy, vulnerability channel, release notes
```

## Hard rules

1. **No attribution to Claude or Anthropic** in commits, PRs, tags, releases or published files. Before any push, check
   `git log --format=%B origin/main..HEAD`.
2. **No push or merge to `main` without the maintainer's explicit approval.** Work on a branch.
3. **The plugin folder holds only `.md`, `.json`, `.png` and one `LICENSE`** (the directory rejects unknown
   extensions such as `LICENSE.upstream`; upstream license texts live in `NOTICE.md`): no scripts, hooks, MCP servers, `#!` lines,
   files named `CLAUDE.md`/`AGENTS.md`, or text telling anyone to install code. The directory's automated check matches
   words anywhere in the plugin folder, README and `plugin.json` included: setup steps, download and shell commands,
   package manager names, `$VARIABLES` and names of config or secret files are rejected, even when harmless (a
   2026-12 rejection of a sibling plugin). The 2.0.4 rejection added hook names, agent instruction file names and
   config paths, CLI options and slash commands, IP addresses, character codes, code-like names, package-manager
   setting keys, header and function names in code spans, and links that are not plain `[text](target)`. Name
   ecosystems and controls in words, not tools or identifiers; SQL in code spans is fine. Keep the `/plugin install`
   line in the root README only. `test_no_terms_the_directory_check_flags` enforces this.
4. **Skills stay policy-compliant:** frontmatter only `name`, `description`, `license`, `metadata`; description at most
   400 characters with a "Not for" clause; `SKILL.md` at most 150 lines; no coercive or always-on triggers, no chaining
   other skills as required; the agent never edits settings, CLAUDE.md, memory or hooks on its own; production writes,
   production queries and credentials always need the user's approval. No hidden text, no Anthropic endorsement.
5. **No names that collide** with built-in commands or with plugins already in the directory (the forbidden list is in
   the tests). Native features are mentioned only as one dated line, "If your agent is Claude Code: ...", phrased as a
   suggestion to the user.
6. **Descriptions match behavior.** README, manifests and keywords claim only what the skills do.

## Versioning and releases

- Version lives in `plugins/handrail/.claude-plugin/plugin.json`, the marketplace entry and `metadata.version` in
  every `SKILL.md`; a test enforces that they match. Any change inside `plugins/handrail/` needs a version bump and a
  `CHANGELOG.md` entry.
- 2.0.0 (2026-12-10, branch `release/2.0.0`): rewrite from 40 skills to 6, renamed to Handrail, refocused on
  security on 2026-12-14. Not yet submitted to the
  directory; the plugin name is permanent after the first release.
- 2.0.1 (2026-12-14): repository renamed to `marcanacleto/handrail`, leftover 1.0.0 root manifest removed.
- 2.0.2 (2026-12-14): directory-readiness fixes (icon declared, privacy wording, narrower `evidence-for-done`).
- 2.0.3 (2026-12-14): plugin text cleared of the words the directory check flags.
- 2.0.4 (2026-12-14): portal validation fixes (upstream licenses in NOTICE, icon in `.claude-plugin/`, quoted
  descriptions).
- 2.0.5 (2026-12-14): second pass for the directory policy check (identifiers, agent files, hooks, options).
- Tell Anthropic about material changes after listing (directory policy 3H).

## Before every commit

```
python -m unittest discover -s tests -v
claude plugin validate plugins/handrail --strict
```

## Content rules

- Every `references/*.md` file has `Last verified: YYYY-MM-DD`, primary source URLs and a "Not verified" section, and
  is linked from its `SKILL.md` with a "read when" line. Facts verified on 2026-12-10 are due for review by
  2027-03-10, starting with the native-feature lines and the "Not verified" items.
- English, agent-agnostic prose; rewrite, never paste upstream text. Keep `NOTICE.md` accurate about what derives from
  obra/superpowers and addyosmani/agent-skills.
- No benchmark or quality claims until evals were run; say "not measured".
- English and Portuguese docs change together: `README.md` / `README.pt-BR.md` and `CLAUDE.md` / `CLAUDE.pt-BR.md`.
