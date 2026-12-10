# Post-mortem template, severity example and sources

Last verified: 2026-12-10

Read when: setting severity or update cadence for a team with no policy, writing or reviewing a post-mortem, or
checking where the declaration and post-mortem criteria in SKILL.md come from.

## Sources behind SKILL.md

| Claim in SKILL.md | Source |
|---|---|
| Declare if a second team is needed, customers can see it, or it is unsolved after an hour of focused analysis | Google SRE Book, ch. 14 "Managing Incidents": https://sre.google/sre-book/managing-incidents/ |
| Incident command roles (command, operations, communication, planning); priorities: stop the damage, restore service, keep evidence for root-cause analysis | same chapter |
| Post-mortem triggers: user-visible downtime or degradation past a threshold, any data loss, on-call intervention such as rollback or traffic rerouting, resolution time past a threshold, monitoring failure where a human found the problem; any stakeholder may request one | Google SRE Book, ch. 15 "Postmortem Culture": https://sre.google/sre-book/postmortem-culture/ |
| Blameless: focus on contributing causes, assume good intent given the information people had | same chapter |
| Action items each have an owner, a tracking number, a priority and a verifiable end state; the example tables use prevent, mitigate, detect, investigate and repair; changing systems is preferred over changing human behaviour | Google SRE Workbook, "Postmortem Culture: Learning from Failure": https://sre.google/workbook/postmortem-culture/ |
| A user-affecting outage gets at least one high-priority (P0 or P1) action item | Google SRE Workbook, same chapter |
| Security incident response guidance current at NIST | NIST SP 800-61 Rev. 3, Incident Response Recommendations and Considerations for Cybersecurity Risk Management: A CSF 2.0 Community Profile (final 2025-04-03; supersedes Rev. 2, 2012); organised around CSF 2.0 functions, not a fixed containment sequence: https://csrc.nist.gov/pubs/sp/800/61/r3/final |

## Severity and cadence: example only

Replace with the team's policy. Severity follows user impact, not technical interest.

| Level | Meaning | Response | Update cadence |
|---|---|---|---|
| SEV1 | Core function down, data loss, or security breach | Everyone needed, lead named at once | every 15 min |
| SEV2 | Major feature degraded, workaround exists | Owner plus backup | every 30 min |
| SEV3 | Minor or partial impact | Business hours, ticket | daily or on change |

Raise severity freely and lower it only with evidence. An update with "no change, next update at hh:mm UTC" still goes
out on time.

## Post-mortem template

```
# Post-mortem: <title>
Incident: <ID>  Date: <YYYY-MM-DD>  Duration: <start-end UTC>  Severity: <level>
Authors: <everyone who took part, not only the lead>   Status: draft | reviewed | final

## Summary
Two or three sentences: what broke, who was affected, how it ended.

## Impact
Users or tenants affected, failed requests or error rate, duration, data lost or repaired, money, SLO budget used.
Numbers with their source query or dashboard; "unknown" is allowed if stated.

## Timeline (UTC)
hh:mm  first bad signal (even if nobody saw it)
hh:mm  detected, by what
hh:mm  declared
hh:mm  each mitigation attempt and result
hh:mm  resolved (baseline held for <window>)

## Time to know, time to act
Signal to detection: <min>. Detection to declaration: <min>. Declaration to mitigation: <min>.
Why each gap was that long.

## Contributing factors
The conditions that together made the failure possible: trigger, latent defect, missing guard, detection gap,
process gap. Several factors are normal; "human error" is a starting question, not a finding.

## What went well / what went poorly / where we got lucky

## Temporary mitigations
Each one and whether it was reverted or adopted, with date.

## Action items
| Action (verifiable end state) | Type: prevent / detect / mitigate / repair / investigate | Priority | Owner | Due | Ticket |
```

Rules for action items:
- At least one prevent or mitigate item at high priority when users were affected.
- Concrete end state: "alert when queue age exceeds 5 min for 10 min, routed to on-call, runbook linked", not
  "improve monitoring".
- Prefer guards, automation, validation and tests over training and reminders.
- A regression test or guard for the triggering defect.
- Each detection gap becomes a detect item; each stale runbook step becomes a repair item.

Before sharing: remove or mask emails, IPs, account IDs, tokens, request bodies and customer names copied from logs.
Name people by role in the analysis; names belong only in the author and owner fields.

## Not verified

- The severity levels and cadences above are a common pattern, not taken from a primary source; they are an example.
- The Workbook's P0 to P2 priority scale is Google-internal; map it to the team's own priority scale. Restricting
  the high-priority item to the prevent or mitigate types is this skill's addition, not the Workbook's.
- The security row in SKILL.md (revoke an exposed credential at once as containment; otherwise isolate and preserve
  logs before wiping) is operational practice, not a sequence taken from NIST SP 800-61 Rev. 3. The common claim that
  rotating credentials early alerts an attacker was not confirmed from a primary source and is not relied on here.
- Preferring several contributing factors over one blamed root cause follows the cited chapters; the skill's
  wording, and its choice not to use a five-whys chain, is the skill's own opinion.
- The time-to-know and time-to-act split is a practice, not a named metric from the cited sources.
