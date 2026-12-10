# Rollout playbook for deployed services

Last verified: 2026-12-10

Read this when planning or running path B (a deployed service): before the first rollout stage, when deciding to
advance, hold or roll back, when adding or removing a feature flag, or when an error budget is low.

## Stage plan

| Stage | Population | Minimum hold | Purpose |
|---|---|---|---|
| 0. Dark deploy | Flag off or zero traffic | Until health checks and error logs are clean | Prove the artifact starts and the old path is unchanged |
| 1. Internal | Team or staff accounts | One full business cycle of their usage | Catch obvious breakage with friendly users |
| 2. Canary | Small slice (for example 1 to 5 percent) vs a concurrent control slice | Long enough to cover peak traffic for the change | First real signal; compare canary to control, not to yesterday |
| 3. Wider | Larger steps (for example 25, 50 percent) | Same comparison per step | Find load-dependent and rare-path problems |
| 4. Full | 100 percent | Agreed watch window | Then remove the flag and the dead path |

The percentages and durations are example defaults; set your own from traffic volume and how fast problems
surface. Run one canary at a time so signals do not overlap.

## Decision table

Example defaults; define your own and write them in the plan before stage 2. Compare the canary population against
the concurrent control, and also check absolute SLO targets, because both groups can degrade together.

| Signal (canary vs control) | Advance | Hold and investigate | Roll back |
|---|---|---|---|
| Error rate | Within about 10 percent of control | Clearly above control but under 2x | 2x control or more |
| p95 latency | Within about 20 percent | 20 to 50 percent worse | More than 50 percent worse |
| New error types | None | New type, rare | New type, recurring or user-facing |
| Key business metric | Neutral or better | Small drop that may be noise | Clear drop |
| Error budget burn | At or below the normal pace | Faster than normal pace | Fast burn that would exhaust the budget in the window |
| Data integrity or security issue | | | Any occurrence: roll back and treat as an incident |

Rules of use:
- Prefer few, attributable, user-facing signals (failed requests, latency) over noisy resource metrics such as raw
  CPU, which change for reasons unrelated to the release and train people to ignore the canary.
- Metric aggregation windows should not be longer than the stage itself.
- A hold is a decision: write down what is being investigated and when the hold ends.

## Error budget gate

Source for the policy shape: Google SRE Workbook, example error budget policy,
https://sre.google/workbook/error-budget-policy/. In that example the budget is measured over a rolling four-week
window, and when it is exhausted all changes and releases stop except P0 fixes and security fixes until the service
is back within its SLO.

Adapt it to the team's own SLO and policy; if the team has no SLO, say so in the plan and use the decision table
alone rather than inventing a budget.

## Canary practice

Source: Google SRE Workbook, Canarying Releases, https://sre.google/workbook/canarying-releases/

- Compare against a concurrent control population, not before vs after, to separate the change from time effects
  such as weekday vs weekend traffic.
- Start with clear-cut signals (crashes, request failures) on a small population; add subtler metrics as the
  population grows.
- Components (binaries, configuration, flags) change at different rates, and flags let a feature launch be
  separated from a binary release.
- Changes in the observed metrics should be clearly attributable to the change being canaried; run one canary at a
  time to avoid contaminated signals.

Recommendation (not from the source above): roll binaries, configuration and flag changes out separately where the
pipeline allows it, so a bad signal points to one cause.

## Feature flag lifecycle

Source for categories and carrying cost: Pete Hodgson, Feature Toggles, https://martinfowler.com/articles/feature-toggles.html

| Flag kind | Expected life | Note |
|---|---|---|
| Release flag | Short: removed after full rollout | Hides unfinished or risky code so main stays deployable |
| Experiment flag | As long as the experiment needs | Consistent assignment per user |
| Ops flag / kill switch | Mostly short; a few long-lived kill switches | Must change without a redeploy |
| Permission flag | Can be long-lived | Per-user or per-group entitlement |

Every new flag carries: owner, kind, expiry date, removal task created at the same time, both states tested in CI.
Avoid nesting flags; each nested flag doubles the states to reason about. Treat flags as inventory with a cost.

## Rollback levers, cheapest first

1. Flag off (seconds, no deploy). Confirm the old path still works with data written by the new path.
2. Traffic shift back to the previous artifact if it is still running (blue-green or weighted routing).
3. Redeploy the previous artifact. Before using it, check it runs against the current schema and config.
4. Roll forward with a fix when no backward lever is safe (for example after a contract step of a schema change).

Record for each lever: who can pull it, expected time, and when it was last exercised.

## Telemetry gate (at most five lines in the plan)

1. Two to four questions on-call will ask about this change ("are checkouts failing for the new path?").
2. The signal that answers each question: metrics say that something is wrong, traces say where, logs say why.
3. One symptom-based alert tied to the change, with a runbook link: what it means, first query, escalation.
4. Proof the alert fired once in a test and reached the right channel.
5. Where the dashboard for the rollout lives.

## Not verified

- Specific threshold numbers (10 percent, 2x, 20 and 50 percent) and stage percentages: these are example defaults
  carried over from prior practice, not taken from a primary source.
- Whether the SRE Workbook policy has been revised since this read; the four-week window and freeze exceptions are
  from the example policy page only.
- Vendor feature-flag product behaviors (targeting, percentage stickiness, audit logs): not checked.
