# Handrail

Handrail is a small set of skills for the security and data mistakes that coding agents make while they write code:
an endpoint that returns another customer's record, an LLM feature that follows instructions hidden in a document, a
webhook that trusts an unsigned body, a package name the model invented, a migration that locks a live table, or a
"fixed" claim with no proof. Each skill acts at the moment the code is designed and written, gives the agent a short
procedure and the checks it applies, and ends with an output you can review.

Handrail does not scan finished code. Built-in review and security-review commands and other security plugins find
problems after the fact; Handrail helps the agent avoid writing them, and suggests those tools when it is time to check.

## Getting it

Add Handrail from your agent's plugin directory. Setup steps for other cases are in the
[repository README](https://github.com/marcanacleto/handrail#readme).

## Skills

| Skill | Use it when |
|---|---|
| `access-control-design` | writing or changing a handler, query or job that takes a client-supplied id, touches tenant data, or changes roles, invites or ownership |
| `llm-feature-security` | building a feature that calls an LLM with tools, retrieval, memory or rendered output |
| `change-risk-review` | writing code at an external boundary: webhook receivers, server-side URL fetches, uploads, retried payments, new secrets or security config, computed delete paths, personal data sent somewhere new |
| `dependency-intake` | adding, upgrading or removing a package, CI action or image; triaging audit findings or a compromised package |
| `schema-change-safety` | changing the schema of a live database: add, drop or rename columns, types, indexes, constraints, backfills |
| `evidence-for-done` | before saying a bug is fixed or code is faster, and when re-checking delegated work |

## Examples

- **Example: an "orders by id" endpoint.** Ask "add an endpoint that returns one order by id for the customer
  portal". The agent writes down who may read which order, enforces it server-side in one named place with the
  tenant filter in the query, and adds tests where a second user and a second tenant get a denial.
- **Example: a support bot with retrieval.** Ask "let the bot answer from our help-center articles and open tickets".
  The agent keeps retrieved text as untrusted data, limits the bot's tools to narrow actions with the user's own
  permissions, blocks exfiltration through rendered links and images, and adds a test document with hidden
  instructions.
- **Example: a payment webhook.** Ask "add a Stripe webhook that marks orders as paid". The agent verifies the
  signature over the raw body, dedupes on the event id, re-fetches the order before marking it paid, and names a test
  that fails without each control.
- **Example: a dependency-update PR.** Ask "should we merge this Renovate PR that bumps our HTTP client?". The agent
  checks that the package and version are real and healthy, reviews the lockfile diff and the scripts that run when a
  package is added, and states the risk before you merge.
- **Example: renaming a column in production.** Ask "rename the users column `fullname` to `display_name`, the app is
  live". The agent plans expand and contract steps across separate deploys, says which step can be rolled back and
  how, and asks before running anything against a shared database.
- **Example: "it's fixed".** After a bug fix, the agent shows a regression test that fails without the fix and passes
  with it, instead of only saying the bug is gone.

## How this differs

Handrail works alongside general process packs and built-in planning, review and verification commands. Where an
agent offers a native feature for a step, the skill suggests it to you in one line instead of re-implementing it.

## Privacy and support

Handrail is Markdown only: no scripts, event handlers or servers, and it makes no network calls or data collection of
its own. Some skills ask your agent to look up public package registries and advisories and to run your project's own
test, build, audit or migration commands; anything that touches production or a shared database waits for your
approval. See the
[privacy policy](https://github.com/marcanacleto/handrail/blob/main/PRIVACY.md). Questions and bugs:
[GitHub issues](https://github.com/marcanacleto/handrail/issues). Security reports:
[SECURITY.md](https://github.com/marcanacleto/handrail/blob/main/SECURITY.md).

Quality impact: not measured yet.

MIT License. Credits to upstream projects in the NOTICE file.
