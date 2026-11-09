---
name: release-and-changelog
description: Use when cutting a release, choosing a version number, or writing release notes. Covers semantic versioning, changelog format, release checklist, tagging, rollout and rollback.
---

# Release and Changelog

## Overview

A release is a promise to consumers about what changed and what might break. Version numbers carry meaning, the changelog explains it, and the release process makes it repeatable. For pre-release readiness and rollout strategy see `engineering-playbook:shipping-and-launch`; for commit and branch conventions see `engineering-playbook:git-workflow-and-versioning`.

## Choose the version (semantic versioning)

`MAJOR.MINOR.PATCH`

| Bump | When |
|---|---|
| MAJOR | Any backward-incompatible change to the public contract (API, CLI flags, config, file formats, behavior consumers rely on) |
| MINOR | Backward-compatible new functionality; deprecations |
| PATCH | Backward-compatible bug fixes only |

Rules:
- Define what the **public contract** is, and write it down. Everything else may change freely.
- Removing a deprecated feature is a MAJOR change. Deprecate in a MINOR release first with a migration path (`engineering-playbook:deprecation-and-migration`).
- `0.y.z` is for initial development; state your stability expectations explicitly.
- Pre-releases: `1.4.0-rc.1`; build metadata after `+`.
- If unsure between two levels, choose the higher one.

## Changelog

Keep a human-written `CHANGELOG.md`, newest first, written **for users, not for committers**. Do not paste the commit log.

```markdown
## [1.4.0] - 2026-11-09
### Added
- New `--format json` option for `export`.
### Changed
- Default timeout raised from 10s to 30s.
### Deprecated
- `--legacy-output`; removal planned for 2.0.
### Removed
### Fixed
- Crash when the input file is empty (#123).
### Security
- Upgraded parser to fix CVE-XXXX-YYYY.

[1.4.0]: https://example.com/compare/v1.3.2...v1.4.0
```

Guidelines:
- Group by Added / Changed / Deprecated / Removed / Fixed / Security.
- Write the impact in one line: what changes for the reader and what they must do.
- Call out **breaking changes** and migration steps prominently.
- Keep an `Unreleased` section updated as changes merge; promote it at release time.
- Link issues and comparison URLs.

## Release checklist

1. **Scope frozen**; release branch or commit chosen.
2. **Green**: full test suite, lint, type-check, build from a clean checkout, security and dependency audit (`engineering-playbook:dependency-and-supply-chain-audit`).
3. **Verify** the built artifact, not just the source: install it fresh and smoke-test the main flows (`engineering-playbook:verification-before-completion`).
4. **Version bump** in one commit; update the changelog and any docs or migration guides.
5. **Tag** an annotated, ideally signed tag `vX.Y.Z` on the exact commit that was tested. Never move or reuse a published tag.
6. **Build and publish from CI** with reproducible, provenance-recorded builds; avoid publishing from a laptop.
7. **Release notes**: reuse the changelog entry; add upgrade instructions.
8. **Roll out gradually** where you can (canary, staged percentage, feature flags) with watched metrics and a defined abort threshold.
9. **Announce** to the people who need to know.
10. **Post-release**: monitor error rates and key metrics for an agreed window; keep the rollback ready.

## Rollback and hotfix

- Prefer **roll-forward with a patch release** for published packages (you cannot unpublish safely); yank or deprecate a bad version in the registry if it is dangerous.
- For services, roll back to the previous artifact; confirm schema compatibility first (`engineering-playbook:safe-database-migrations`).
- A hotfix is a normal release with a smaller scope: branch from the released tag, fix, test, bump PATCH, tag, publish, then merge back.
- Document every rollback in the changelog or an incident record (`engineering-playbook:incident-response-postmortem`).

## Red flags

- Breaking change shipped in a MINOR or PATCH
- Changelog is a raw commit dump or missing
- Tag created before tests finished, or moved after publish
- Releasing from an unreviewed or dirty working tree
- No rollback plan
- Publishing credentials on developer machines
- "Friday evening release"

## Exit checklist

- [ ] Version number matches the nature of the change
- [ ] Changelog and migration notes written
- [ ] All checks green on the exact release commit
- [ ] Built artifact installed and smoke-tested
- [ ] Annotated tag on the tested commit
- [ ] Published from CI
- [ ] Rollout, monitoring and rollback plan in place
