# Threat pass checklists

Last verified: 2026-12-10

Use per boundary crossing. Pick the sections for the triggers that apply; skip the rest.

Contents: 1. Four questions and STRIDE prompts. 2. Untrusted writers. 3. Destructive operations on derived paths.
4. Server-side fetches (SSRF). 5. LLM calls. 6. Personal data. 7. Money and rate limits. Sources. Not verified.

## 1. Four questions and STRIDE prompts

The Threat Modeling Manifesto frames the work as four questions: what are we working on, what can go wrong, what are
we going to do about it, did we do a good enough job. STRIDE (Microsoft) is the "what can go wrong" lens:

| Letter | Ask at this boundary | Structural control to prefer |
|---|---|---|
| Spoofing | Can a caller or event claim to be someone else? | signature or mutual auth checked server-side, key id allowlist |
| Tampering | Can the payload, stored record or file change between check and use? | integrity check over raw bytes, parameterized queries, write-once records |
| Repudiation | Could an actor deny an action that moved money or deleted data? | append-only audit event with actor, intent id, before/after |
| Information disclosure | Can data leak via responses, logs, errors, caches, LLM context, backups? | field allowlist on output, redaction at log sink, generic errors |
| Denial of service | Can one actor exhaust CPU, memory, queue, tokens, locks or a paid quota? | size caps, timeouts, shared-store rate limit, budget caps |
| Elevation of privilege | Can a low-privilege actor reach another tenant's data or an admin action? | authorization per resource in one enforced layer, least privilege |

Also ask: what if a third party or dependency is compromised, what if a secret leaks, what happens on partial
failure (half the batch applied).

## 2. Untrusted writers (agent-era boundaries)

Treat as untrusted input, whatever channel delivered it:
- LLM output, including structured output that "looks" valid.
- Tool and MCP server responses, fetched web pages, documents pulled into context.
- Another process's command line or environment, filenames on a shared volume, paths in a job payload, messages on
  a queue another team writes to.
Question per value: who could have written it, and what is the worst thing it can make us do?

## 3. Destructive operations on derived paths

Before a delete, move, truncate or overwrite whose target is computed, require all three, checked after resolving
symlinks: the target sits under an allowlisted root; it is at least one level below that root (the root itself is
never a target); ownership evidence was read before the operation and before any teardown that removes it. On
refusal, log the rejected target and stop. Falling back to a broader default path is the failure this prevents.

Limits worth stating in the review: a marker file inside the tree is self-attestation (anything that writes there can
write the marker), so the expected owner comes from authenticated state; and resolve-then-operate-by-name is a race
where an untrusted process can swap an ancestor (hold the target by descriptor, or guarantee the tree cannot change).
Test to name: "refuses target equal to root", "refuses symlink escaping root", "refuses unowned target".

## 4. Server-side fetches (SSRF)

Any URL a user influences (webhook targets, import-from-URL, image proxy, link preview):
- allowlist scheme and host where the use case allows it;
- resolve the name and reject loopback, link-local, private, unique-local, multicast and other special-purpose
  ranges for IPv4 and IPv6, after normalizing IPv4-mapped and NAT64 forms;
- disable redirect following in the HTTP client;
- connect to the validated IP (keep the hostname for Host, SNI and certificate checks), because a second lookup
  between validation and connection reopens the hole (DNS rebinding).
Tests: "rejects 169.254.169.254", "rejects redirect to internal host", "rejects hostname resolving to private IP".

## 5. LLM calls

Map to the OWASP Top 10 for LLM Applications 2025:
- Output is untrusted (LLM05 Improper Output Handling): never into eval, SQL, shell, HTML sinks or file paths;
  parse, validate against a schema, then encode.
- Prompt injection is assumed (LLM01): any untrusted text in context can carry instructions. The system prompt is
  not a security boundary; enforce permissions in code (LLM07 System Prompt Leakage covers the related mistake of
  putting secrets or authorization logic in the prompt).
- Keep secrets, other tenants' data and unneeded personal data out of the context window (LLM02).
- Tools: least privilege per tool, validate every argument, confirm destructive or external actions (LLM06
  Excessive Agency).
- Cap tokens, request rate, recursion and tool-call depth (LLM10 Unbounded Consumption).
- RAG: partition indexes per tenant, validate documents before indexing (LLM08).
Tests: "injected instruction in retrieved document does not trigger tool call", "schema-invalid output is rejected".

## 6. Personal data

- Classify each new field when it is added: non-personal, personal, sensitive (health, finance, location,
  biometrics, government ids, data about minors).
- State the purpose; data with no purpose is breach scope.
- Retention: a TTL and a deletion path that reaches backups, caches, search indexes and analytics copies.
- Sending personal data to an analytics, ad or LLM vendor is sharing; check the team's agreement and consent rules.
- Keep personal data out of logs and telemetry; redact at the sink.
Tests: "export returns all fields of class personal", "delete removes the user from index and cache".

## 7. Money and rate limits

- Amounts in integer minor units or decimal types, currency stored with the amount.
- Authorization on the account being debited, not only on the session.
- Rate limits backed by a shared store once more than one instance serves traffic.
- Every money movement has an audit event and a reconciliation path against the provider's records.

## Sources

- Threat Modeling Manifesto: https://www.threatmodelingmanifesto.org/
- Microsoft Threat Modeling Tool, STRIDE categories: https://learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-threats
- OWASP Top 10 for LLM Applications 2025: https://genai.owasp.org/llm-top-10/
- OWASP SSRF Prevention Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html

## Not verified

- Publication year of the Threat Modeling Manifesto (the page does not state it).
- Current list and numbering of the OWASP Top 10 for web applications (2025 edition); this file avoids web Top 10
  numbers on purpose.
- Language-specific APIs for descriptor-based, no-follow file operations; check the runtime's documentation.
- Data-protection law details (GDPR, CCPA and others) for retention and data-subject rights; ask the team's legal
  owner.
