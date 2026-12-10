---
name: release-and-rollout
description: Cutting a release, version bump, changelog, release notes, tag, publish, yank, API deprecation, canary or feature-flag rollout. Picks the SemVer bump from the public contract, prepares tag, publish and yank for approval, deprecates with usage evidence, stages rollouts with rollback thresholds. Not for live incident rollback, schema migrations, upgrading dependencies, or opening or reviewing PRs.
license: MIT
metadata:
  version: "2.0.0"
---

# Release and rollout

**Core rule:** a release is a promise about one exact, tested artifact. The version number is decided by the
written contract, the tag names exactly the commit that was tested, and every step that reaches users has a stated
way back that was checked before the step, not after.

## Agent guardrail

- Pushing or merging to the default or a release branch, pushing a tag, publishing to a registry, creating a hosted
  release, yanking or deprecating a version, flipping a production flag, deploying, rolling back, and posting release
  notes, advisories or deprecation announcements all act on systems or people that depend on you, and several cannot
  be undone (on npm and crates.io a published version number can never be reused, and other registries have their
  own rules; see references/registries-and-standards.md). Prepare the exact action, show it, and wait for the user's
  explicit yes for that action. One approval covers one action, not the whole release.
- Never ask for, read, print or type a registry, cloud or signing token. Publishing belongs to the user or to CI
  with its own scoped credentials; if a step needs a secret, say which step and stop there.
- Production metrics and logs: read them only with the user's approval, through the access they grant, and report
  aggregates (rates, percentiles, counts), never rows with personal data.
- No force-push, tag deletion, history rewrite or registry unpublish without approval; these are the destructive
  operations that turn a bad release into a confusing one.
- Take the release date from the system clock, not from memory or the model's sense of "today".

## Procedure

**Step 0. Which path?** A package or CLI published to a registry (consumers choose when to upgrade) follows path A.
A deployed service (every user gets the new code) follows path B. A library that also runs as a service does both.
A shipped client (mobile, desktop, firmware) is roll-forward only: gate risky code behind a server-side flag and
use the store's or channel's staged rollout and halt as the hold and roll-back lever. If schema changes ride along,
the expand/contract staging in the schema-change-safety skill applies first.

**Step 1. Write the public contract before choosing a number.** List what consumers can rely on: exported API and
types, CLI commands and flags, config keys and defaults, file and wire formats, exit codes, error codes, documented
behavior. For each change ask "could any consumer observe a difference?" (Hyrum's Law). The written contract
decides the bump; observable changes outside it (message text, ordering, timing) go under Changed with a migration
note and are flagged to the user as "may break parsers", without forcing a MAJOR by default.

| Change in the diff since the last tag | Bump |
|---|---|
| Removes or renames anything in the contract; changes a default, format, exit code or error shape; raises a minimum runtime or platform; tightens validation that used to accept input | MAJOR |
| Adds to the contract without changing existing behavior; marks something deprecated | MINOR |
| Fixes behavior to match the contract; internal change; dependency update that changes nothing observable | PATCH |
| Unsure between two levels | Ask the user; if no answer, take the higher one and say why |
| Version is 0.y.z | The spec allows anything to change; confirm with the user what stability they promise before calling something "minor" |

**Path A: registry package or CLI**

1. Prepare the release commit (or PR): bump the version in every manifest that carries it, check they all agree,
   and write the changelog entry from the diff since the last tag, not from the commit log (see template below).
2. Freeze that commit as the release commit: on the default branch (or a release branch) after an approved merge,
   clean, with CI green on that exact SHA. A green PR is not a green release commit if anything merged after it.
3. Run the full checks on that SHA (tests, build from a clean checkout, lint, the dependency audit). Build the
   artifact the way CI will publish it, install it in a clean, throwaway environment with the package manager's
   frozen install and lifecycle scripts disabled, and smoke-test the main flows. Source-tree tests miss packaging
   bugs (missing files, wrong entry points, dev-only imports).
4. Prepare an annotated tag on that same SHA, then stop for approval before pushing it. Never move or reuse a tag
   that anyone may have fetched; if it is wrong, cut the next version.
5. Publishing is done by CI from the tag, or by the user. Afterwards, confirm the registry shows the version, that a
   clean, throwaway install (frozen, lifecycle scripts disabled) resolves it, and that the artifact checksum or
   provenance matches what CI built.
6. Bad release: prepare a fixing PATCH (or a MINOR that restores compatibility for an accidental break), then the
   yank or deprecation per the registry's rules, mark it `[YANKED]` in the changelog and draft the notice for the
   user to send. Registry behaviors differ: read references/registries-and-standards.md before yanking.

**Path B: deployed service**

1. Deploy is not release: ship the code dark (flag off, or zero traffic) first, then release by flag or traffic shift.
2. Before the first stage, write: baseline values, the rollout table with numbers, the hold window per stage, who
   watches, and the rollback action with its expected time. Check that the previous artifact still runs against the
   current schema and config; if not, there is no artifact rollback, only roll-forward.
3. Telemetry gate: see references/rollout-playbook.md; no stage 2 without an alert proven to fire.
4. Stage through internal users, then a small canary compared against a concurrent control group, then wider steps.
   At each stage record observed values and the decision. Read references/rollout-playbook.md for the decision
   table, flag lifecycle and error-budget gate.
5. Roll back by the cheapest proven lever: flag off, then traffic shift to the previous artifact, then redeploy the
   previous artifact. A revert-and-push is a new deploy through the whole pipeline, not a rollback.
6. After 100%: keep the hold window, then schedule flag removal (owner and date) and the dead code path deletion.

**Deprecation (either path)**

1. No replacement, no deprecation. Build and prove the replacement first.
2. Advisory by default; compulsory (with a removal date) only when risk or cost justifies it, and then you owe the
   migration guide or tooling.
3. Ship it in a MINOR with the migration path: changelog Deprecated entry, docs, runtime warning, and for HTTP APIs
   the Deprecation and Sunset headers plus a link to the migration guide. Draft the announcement for the user to post.
4. Remove only in a MAJOR (or after the announced sunset for services), with usage evidence. Registry packages: the
   deprecation shipped in at least one MINOR and the announced window passed; downloads are a trend, not proof of
   zero use. Services and internal APIs: aggregate calls per client, key class or version over the declared window,
   read only with the user's approval and access (no request rows), plus a code search across known consumers.

**References**
- references/registries-and-standards.md: read when yanking, deprecating or unpublishing on a registry, writing
  HTTP deprecation headers, or when a bump or changelog question depends on SemVer or Keep a Changelog wording.
- references/rollout-playbook.md: read when planning stages, deciding advance, hold or roll back, adding or removing
  a flag, writing the telemetry gate, or when the error budget is low.

## Pitfalls

- Version derived from commit prefixes alone: a "fix:" that changes a default or an error code is MAJOR. The diff
  against the written contract decides, not the message.
- Tag created before CI finished on that SHA, on a commit before the version bump, or on one later rebased.
- Unpublishing instead of yanking: it breaks every lockfile that pinned the version.
- Rollback that was never exercised, or an old artifact that cannot read data written by the new one.
- Flags with no owner or expiry; nested flags; only one flag state tested in CI.
- Deprecation warning shipped together with the removal, so consumers never saw the warning.

## Output template

```
Release plan: <name> <old> -> <new>   Path: A (registry) | B (service) | shipped client
Contract touched: <items>   Bump: <MAJOR|MINOR|PATCH> because <diff evidence>   Flagged outside contract: <items>
Release commit: <sha>   Checks on that sha: <command -> result>
Artifact smoke test: <how installed, what ran, result>
Changelog entry: <draft, Keep a Changelog sections>
Actions needing approval (one by one): <branch merge | tag push | publish | flag flip | deploy | yank | announcement>
Rollout table (B): stage | population | hold | advance if | hold if | roll back if | observed | decision
Rollback: <lever> <expected time> <checked how>
Deprecations: <item> <replacement> <announce version/date> <removal version/date> <usage evidence>
Open questions for the user: <list>
```

## Evidence block

Report each claim as `claim -> command or observation -> result`. Required: the release commit SHA (with the bump
in it) and the checks run on it; the artifact install and smoke test; manifests agreeing on the version; for
services, observed values at every gate next to the thresholds; for removals, the usage evidence and its window.
A claim without proof is reported as "not verified", not as done.

If your agent is Claude Code: suggest the user run /loop during each hold window with a read-only prompt that checks aggregate canary-vs-control metrics through access they approved and only reports, never flipping a flag or rolling back (verified 2026-12-10).

## Make it stick

Rules the user may paste into REVIEW.md or use as a /goal condition; write them to a repo file only if the user asks
now. Settings, memory, instruction files and hooks stay untouched.

- "In a release PR at or above 1.0.0, an incompatible public-contract change without a MAJOR bump is Critical; in
  other PRs, a contract break with no changelog entry under Changed or Removed is a finding."
- "A release PR whose manifests disagree on the version, or whose changelog lacks the new version, is Critical."
- "A new feature flag without an owner and an expiry date is a finding."
- "Removing a deprecated item needs linked evidence: the MINOR that shipped the deprecation and the elapsed window
  (registry package), or aggregate zero calls by caller over the declared window (service or internal API)."
- Goal condition: "the release commit SHA, its passing check output and the artifact smoke test are shown in the
  conversation". Stop hook idea: block the end of a turn while manifests disagree on the version.
