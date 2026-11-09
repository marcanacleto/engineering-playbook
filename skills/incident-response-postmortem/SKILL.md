---
name: incident-response-postmortem
description: Use when a production system is degraded or down, or after one was. Covers triage, mitigation before root cause, communication, evidence preservation, and a blameless post-mortem with tracked follow-ups.
---

# Incident Response and Post-mortem

## Overview

During an incident the goal is **restoring service**, not understanding it. Root-cause work comes after the bleeding stops, using `engineering-playbook:systematic-debugging`. Afterwards, turn the pain into durable fixes with a blameless post-mortem.

## Phase 1: Declare and triage (first 5 minutes)

1. **Declare it.** Say "incident" out loud (channel, ticket). Naming it triggers coordination.
2. **Assign roles**, even on a small team: *Incident lead* (decides, does not type commands), *Operator* (executes), *Scribe* (timeline). One person may hold two roles; never all three.
3. **Assess severity** by user impact, not by technical interest:

| Level | Meaning | Response |
|---|---|---|
| SEV1 | Core function down, data loss or security breach | All hands, updates every 15 min |
| SEV2 | Major feature degraded, workaround exists | Owner + backup, updates every 30 min |
| SEV3 | Minor or partial impact | Normal hours, ticket |

4. **Start the timeline.** Timestamped lines: what was observed, what was done, by whom.

## Phase 2: Mitigate before diagnosing

Prefer the **fastest reversible** action:

```
Recent deploy?          -> roll back / disable the feature flag
Traffic spike?          -> rate-limit, shed load, scale out
Bad dependency?         -> fail over, enable degraded mode, circuit-break
Bad data or migration?  -> stop writers first, then assess (see safe-database-migrations)
Unknown?                -> capture evidence, then restart/failover the smallest unit
```

Rules:
- **Preserve evidence before destroying it**: logs, metrics snapshots, heap/thread dumps, the exact failing request.
- One change at a time; write it in the timeline.
- Do not make a risky "clever" fix under pressure. Rollback beats hotfix.
- A security incident changes the order: contain and preserve first, notify per policy, rotate credentials.

## Phase 3: Communicate

- Internal: one channel, one lead, updates on the promised cadence even if the update is "no change".
- External: honest, specific, no speculation. State impact, what you are doing, and when the next update comes.
- Never promise an ETA you cannot back.

## Phase 4: Resolve

Declare resolved only when the **user-facing symptom** is gone and metrics are back to baseline for a sustained period. Record the end time. Schedule the post-mortem within a few days while memory is fresh.

## Phase 5: Blameless post-mortem

Systems fail; people respond reasonably given what they knew. Ask "what made this possible?", never "who did this?".

Template:

```markdown
# Post-mortem: <title>
Date / duration / severity / author

## Summary
Two or three sentences: what broke, who was affected, how it ended.

## Impact
Users, requests, revenue, data. Numbers, not adjectives.

## Timeline (UTC)
hh:mm  detection
hh:mm  mitigation attempts and results
hh:mm  resolution

## Root cause(s)
The chain of conditions, not a single "human error". Use five-whys until you reach a system or process.

## What went well / what went poorly / where we got lucky

## Detection and response gaps
How long until we knew? Until we acted? Why?

## Action items
| Action | Type (prevent / detect / mitigate) | Owner | Due |
```

Action-item rules: each has an **owner** and **due date**, is concrete ("add alert on queue age > 5 min", not "improve monitoring"), and is tracked in the normal backlog. Prefer fixes that remove the class of failure (automation, guardrails, tests) over reminders and training. Add a regression test for the triggering defect, and feed detection gaps into `engineering-playbook:observability-and-instrumentation`.

## Red flags

- No named lead; everyone debugging in parallel
- Investigating root cause while users are still down and a rollback is available
- Several changes at once, none recorded
- Post-mortem that ends with "be more careful"
- Action items without owners
- Post-mortem skipped because "we know what happened"

## Exit checklist

- [ ] Service restored and confirmed by user-facing signals
- [ ] Timeline complete
- [ ] Root cause chain documented
- [ ] Action items have owners and dates and are in the backlog
- [ ] Regression test or guardrail added
- [ ] Post-mortem shared with everyone affected
