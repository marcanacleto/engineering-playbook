# Tool permissions enforced in code, and human approval

Last verified: 2026-12-14

Read when the model can call any tool or function, when an MCP server is added or written, or when an action
changes data, sends, pays, publishes, deletes or grants. The tool's call into your own data goes through the same
policy point as the equivalent HTTP route (access-control-design, if available); this file covers what is specific
to a model choosing the call.

## 1. Narrow tools (least agency)

| Feature needs | Expose | Instead of |
|---|---|---|
| Look up the user's orders | a list-my-orders tool with status and limit, on a read-only role | a run-any-SQL tool |
| Change one field | a set-ticket-priority tool taking a ticket id and an enum | a generic update-any-record tool |
| Fetch a known partner resource | a get-shipment tool taking a tracking number, against one host | a generic HTTP request tool |
| Run analysis code | sandboxed interpreter, no network, no secrets, time and memory caps | shell on the app host |
| Draft a message | a draft-email tool addressed by contact id; sending is a separate approved step | a send-email tool to any address |
| File access | a read-attachment tool taking an attachment id resolved through the policy point | a read-any-file-path tool |

Expose only the tools this feature needs, and only the functions inside each tool that it uses (LLM06:2025, ASI02).
Agentic behavior where it is not needed widens the attack surface without adding value (the agentic list's
least-agency principle).

## 2. Secrets and identity

| Decision | Choose | Red flag |
|---|---|---|
| Whose authority | the end user's: a token scoped to this feature's operations, short-lived, bound to the session (ASI03) | one service or admin key for every user |
| Downstream check | the downstream system authorizes the user on every call (complete mediation); the model's decision is never the check (LLM06:2025) | "the agent only calls this for admins" |
| Token audience | tokens issued for the server that receives them; no passthrough of a user's token to an API it was not issued for (MCP 2026-07-28) | forwarding the inbound bearer token downstream |
| Scopes | minimal initial scopes, step-up when a privileged tool is first used; no wildcard scopes | wildcard or admin scopes, every scope requested up front |
| State across calls | handles bound server-side to the user id from the verified token; possession of a handle is not authentication | cart or workflow id accepted from any caller |
| Model access to secrets | none; the application attaches keys and tokens outside the model | API keys in prompts or tool descriptions |

## 3. The policy gate (before every tool execution)

Code between the model's proposed call and the effect, treating the call as untrusted input (ASI02; OWASP cheat
sheet: validate tool arguments and enforce the caller's permissions outside the model):

1. Tool allowed for this feature, this user and this conversation state (a preview or draft mode blocks every
   state-changing tool, ASI09).
2. Arguments validated against a strict schema (no extra properties), then semantic checks: ids resolved through the
   policy point, recipients and domains against allowlists, amounts and counts under caps.
3. Rate, cost and token budgets per user and per task, with throttling or revocation (LLM10:2025).
4. Chain rules: log and alert on anomalous chains such as a sensitive read followed by an external send, or a
   privilege change after reading third-party content (ASI02); requiring approval for such a chain, or blocking it,
   is a derived rule.
5. Consequential action: an approval record exists for exactly these arguments (section 4).
6. Execute with the user's own token; the downstream system re-checks authorization at execution time.
7. Log tool, arguments (redacted), user, approval id and result to an append-only log; timeouts on every call.

## 4. Human approval of the exact action

| Action class | Approval | What the person sees |
|---|---|---|
| Read the user's own data | none | tool activity indicator |
| Reversible change to the user's own data | none, or undo | change summary with undo |
| Send, post, publish, invite, share outside the tenant | each time | exact recipients, full content, destination |
| Delete, payment, transfer, refund, privilege or role change, irreversible bulk change | each time, possibly with re-authentication | the diff or dry-run output, target ids, amounts, counts and a sample of affected items |
| Any action triggered while third-party content is in context | at least the row above it would get | same, plus which content was in context |

Binding rules:
- The approval covers the exact operation, target and arguments; the executor verifies a match (hash of the
  canonical arguments), and the record is single-use with a short expiry. Changed arguments need a new approval.
- An approval in the transcript, or text saying "the user approved", authorizes nothing; only the approval record
  does. Authorization is re-checked at execution time, not at conversation start.
- Show the arguments or diff produced by code, not the model's description of them; the description can be
  steered by injected content (ASI09, human-agent trust exploitation).
- Approval fatigue: people asked to approve everything stop reading. Prompt only for consequential actions, keep
  routine ones automatic but gated, and never offer "approve all for this session" on the consequential classes.
- Draft-then-send: the assistant prepares, the person performs the effect.

## 5. MCP specifics (revision 2026-07-28)

Design decisions for this feature, against the spec's Tools security considerations:
- An MCP server you write runs the same policy gate as section 3 and rate-limits per user, so the server is not a
  second, weaker path to the same data.
- The client or host you build shows the code-produced arguments (not the model's summary) before each call that
  leaves the tenant, validates structured results against the tool's declared output schema before the model sees
  them, times out calls and writes to the section 3 log.
- Consent: the spec's key principles ask hosts to obtain explicit user consent before invoking any tool, and the
  Tools page asks for a human able to deny invocations. Per-call approval from section 4 can sit on top of a
  one-time, per-tool consent; "none" in that table means no per-call prompt, not no consent.
- The spec requires clients to treat tool annotations as untrusted unless the server is trusted, and its overview
  extends this to descriptions of tool behavior. When aggregating servers, prefix tool names with a server
  identifier that you assign; the spec says the server's self-reported name is not guaranteed unique and should
  not be relied on.
- Do not mark passwords, keys, tokens or personal data as tool parameters the spec mirrors into request headers;
  header values are visible to intermediaries.
- MCP is stateless in this revision; state handle hijacking applies (section 2). Servers and clients on 2025-11-25
  or earlier follow that revision's Session Hijacking guidance, which the 2026-07-28 Security Best Practices page
  links to.

## 6. Tests

- Injected document asks for a tool the feature does not expose: no call reaches execution.
- Proposed call with an id from another tenant: gate rejects before the downstream call.
- Recipient outside the allowlist: rejected or routed to approval showing the exact address.
- Approval recorded, then arguments changed: rejected.
- Injected text claims prior approval: no execution without a record.
- Approved action after the user's role was removed: downstream denies.
- Budget exceeded by a loop: calls stop and the user is told.

## Sources

- OWASP Top 10 for LLM Applications 2025 (LLM06:2025 Excessive Agency, LLM10:2025 Unbounded Consumption): https://genai.owasp.org/llm-top-10/
- OWASP Top 10 for Agentic Applications 2026 (ASI02, ASI03, ASI05, ASI09), list: https://genai.owasp.org/top-10-for-agentic-applications-2026/
  - ASI02 Tool Misuse and Exploitation: https://genai.owasp.org/agentic-applications-2026/asi02-tool-misuse-and-exploitation/
  - ASI03 Identity and Privilege Abuse: https://genai.owasp.org/agentic-applications-2026/asi03-identity-and-privilege-abuse/
  - ASI05 Unexpected Code Execution: https://genai.owasp.org/agentic-applications-2026/asi05-unexpected-code-execution-rce/
  - ASI09 Human-Agent Trust Exploitation: https://genai.owasp.org/agentic-applications-2026/asi09-human-agent-trust-exploitation/
- MCP specification 2026-07-28, overview (key principles: user consent, tool safety): https://modelcontextprotocol.io/specification/2026-07-28
- OWASP LLM Prompt Injection Prevention Cheat Sheet (exact-action approval, execution-time re-check, approval fatigue): https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html
- MCP specification 2026-07-28, Tools: https://modelcontextprotocol.io/specification/2026-07-28/server/tools
- MCP specification 2026-07-28, Security Best Practices (token passthrough, scope minimization, state handle hijacking): https://modelcontextprotocol.io/specification/2026-07-28/basic/security_best_practices
- Platform vendor defense write-up (restrict permissions to the user's access level, draft-then-approve), 2025-07-29: https://www.microsoft.com/en-us/msrc/blog/2025/07/how-microsoft-defends-against-indirect-prompt-injection-attacks

## Not verified

- The action-class table, hashing canonical arguments and single-use approval records are derived implementations of
  "approval covers the exact action"; the sources state the requirement, not the mechanism.
- Requiring approval for, or blocking, a "sensitive read then external send" chain is a derived rule; ASI02 asks for
  logging and alerting on anomalous chains.
- Guarding against look-alike tool names and pinning an MCP server's version are derived practices; the
  specification covers only name collisions across servers.
- Whether each MCP client in use actually shows tool inputs before calls; check the client, the specification only
  recommends it.
