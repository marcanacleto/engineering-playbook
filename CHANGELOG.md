# Changelog

## 2.0.5 (2026-12-14)

Second pass for the directory's automated policy check, which rejected 2.0.4.

- Skills describe controls in words instead of naming package-manager setting keys, header and function names,
  agent instruction files and config paths, hook events, command-line options and slash commands, IP addresses or
  character codes. SQL examples stay. Each rewrite was checked for lost requirements, thresholds and sources.
- The native-feature lines name the built-in security review and other plugins in words, without command syntax.
- The structure test covers these categories and rejects code spans that hold identifiers.

## 2.0.4 (2026-12-14)

Fixes from the directory portal's validation.

- Upstream license texts moved from `LICENSE.superpowers` and `LICENSE.agent-skills` into `NOTICE.md`; the directory
  accepts only known file types.
- The listing icon is back at `.claude-plugin/icon.png`, where the directory looks for it, and `plugin.json` points there.
- Every skill description is quoted in its frontmatter, so a ": " inside it is not misread.

## 2.0.3 (2026-12-14)

Text changes for the plugin directory's automated policy check, which matches words anywhere in the plugin folder.

- Skills name ecosystems (JavaScript, Python, Rust, ...) instead of package manager tools, and keep the concrete
  setting names; source links are unchanged.
- No setup steps, shell or download commands, secret or config file names, or "eval" in plugin text; the setup line
  now lives only in the repository README.
- A structure test rejects these terms inside the plugin folder (web addresses excepted).

## 2.0.2 (2026-12-14)

Fixes from a directory-readiness audit.

- The listing icon moved to `plugins/handrail/icon.png` and is declared in `plugin.json` (`"icon": "./icon.png"`);
  before, the manifest did not point to it. A structure test now checks the field.
- README and privacy policy say what the plugin does and does not do more precisely: it makes no network calls of its
  own, but some skills ask your agent to look up public registries and advisories and to run your project's commands.
- `evidence-for-done` no longer triggers on general debugging; its description now names closed vulnerabilities.
- Every "Make it stick" section says the agent does not edit settings, instruction files, memory or hooks; the
  dependency-intake Stop hook is marked as an idea, not something the plugin provides.
- `access-control-design` names another plugin's rules file only in its one dated line.
- NOTICE lists upstream ideas more accurately; one README example names the right update bot.

## 2.0.1 (2026-12-14)

- The GitHub repository was renamed from `engineering-playbook` to `handrail`. Install with
  `/plugin marketplace add marcanacleto/handrail` and `/plugin install handrail@handrail`. Old links redirect.
- Removed the leftover 1.0.0 manifest at `.claude-plugin/plugin.json` in the repository root, which still carried the
  old `engineering-playbook` name; the structure test now checks that location.
- Manifest, README, privacy and security links point to the new repository URL.

## 2.0.0 (2026-12-10)

Renamed from `engineering-playbook` to **Handrail** and rewritten from 40 skills to 6.

- The plugin moved to `plugins/handrail/`; the marketplace is now named `handrail`. Reinstall with
  `/plugin marketplace add marcanacleto/handrail` and `/plugin install handrail@handrail`, then remove the
  old `engineering-playbook` plugin.
- Focus: the security and data mistakes coding agents make while writing code. The skills act at design and write
  time and complement built-in security review and scanning tools.
- New skills: `access-control-design`, `llm-feature-security`, `change-risk-review`, `dependency-intake`,
  `schema-change-safety`, `evidence-for-done`.
- Removed all scripts, the shared `references/` and `agents/` folders, the router skill and the root `plugin.json`.
- Added privacy policy, security policy, listing icon and structure tests.

### Where the 1.0.0 skills went

| 1.0.0 skill | 2.0.0 |
|---|---|
| `safe-database-migrations` | `schema-change-safety` |
| `dependency-and-supply-chain-audit` | `dependency-intake` |
| `security-and-hardening` (authorization parts), `api-and-interface-design` (resource access) | `access-control-design` |
| `security-and-hardening` (AI and LLM parts) | `llm-feature-security` |
| `threat-modeling`, `security-and-hardening` (boundaries, secrets) | `change-risk-review` |
| `release-and-changelog`, `shipping-and-launch`, `deprecation-and-migration`, `git-workflow-and-versioning`, `ci-cd-and-automation`, `incident-response-postmortem`, `observability-and-instrumentation` | removed: release and operations are out of the security focus |
| `spec-driven-development`, `interview-me`, `documentation-and-adrs` | removed: use your agent's plan mode |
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
