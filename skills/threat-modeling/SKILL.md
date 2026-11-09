---
name: threat-modeling
description: Use when designing a feature, service or integration that handles untrusted input, sensitive data or privilege boundaries, before implementation. Produces a short model of assets, trust boundaries, threats and mitigations.
---

# Threat Modeling

## Overview

A threat model is a short, structured answer to four questions:

1. **What are we building?**
2. **What can go wrong?**
3. **What are we doing about it?**
4. **Did we do a good enough job?**

Do it at design time, when changes are cheap. Keep it to one or two pages; a model nobody reads protects nothing. Pair it with `engineering-playbook:security-and-hardening` (implementation controls) and `engineering-playbook:spec-driven-development`.

## Step 1: Model the system

Write down, in plain text or a rough diagram:

- **Actors**: users, admins, services, third parties, attackers.
- **Assets**: data and capabilities worth protecting (credentials, PII, money movement, admin rights, availability, integrity of records).
- **Components and data flows**: what talks to what, over which channel.
- **Trust boundaries**: where data or control crosses between zones of different trust (internet to app, app to database, tenant to tenant, service to third party, user to admin).

```
[Browser] ==TLS== |boundary| [API] --> [DB]
                                 |
                              |boundary| [3rd-party webhook]
```

Anything crossing a boundary is where most threats live.

## Step 2: Enumerate threats (STRIDE per boundary crossing)

| Letter | Threat | Question |
|---|---|---|
| S | Spoofing | Can someone pretend to be another user or service? |
| T | Tampering | Can data in transit or at rest be modified? |
| R | Repudiation | Can an actor deny an action? Do we have an audit trail? |
| I | Information disclosure | Can data leak through responses, logs, errors, caches, backups? |
| D | Denial of service | Can one actor exhaust CPU, memory, storage, rate limits or locks? |
| E | Elevation of privilege | Can a low-privilege actor reach higher-privilege functions or other tenants' data? |

Also ask: what if a dependency or third party is compromised; what if a secret leaks; what happens on partial failure.

## Step 3: Rate and decide

For each threat record likelihood, impact and the response:

| Threat | Boundary | Likelihood | Impact | Response | Control / owner |
|---|---|---|---|---|---|

Responses: **mitigate** (add a control), **eliminate** (remove the feature or data), **transfer** (delegate to a vetted service), **accept** (explicit, owned, dated). Prioritize high impact and high likelihood; never leave a row blank.

Prefer controls that are structural (authorization in one enforced layer, parameterized queries, least privilege, schema validation at the boundary) over per-callsite diligence.

## Step 4: Validate

- Every mitigation maps to a **test** or a **monitoring signal** (authorization test per role, abuse-case test, rate-limit test, alert on anomaly).
- Add abuse cases next to the use cases in the spec.
- Revisit the model when a boundary changes: new integration, new data class, new tenant model, new deployment surface.

## Output template

```markdown
# Threat model: <feature>
Scope / date / owners

## Assets
## Data-flow summary and trust boundaries
## Threats and responses  (table above)
## Accepted risks (owner, expiry)
## Test and monitoring plan
## Open questions
```

## Red flags

- "We are behind a firewall / authenticated, so it is fine"
- Modeling only the happy-path actor
- Authorization checked in the UI only
- Secrets, tokens or PII in logs, URLs or error messages
- Threat list with no owners, tests or decisions
- Model written once and never updated

## Exit checklist

- [ ] Assets, actors and trust boundaries listed
- [ ] STRIDE considered at each boundary crossing
- [ ] Every threat has a response and an owner
- [ ] Mitigations tied to tests or monitoring
- [ ] Accepted risks explicit and dated
- [ ] Model stored with the design docs
