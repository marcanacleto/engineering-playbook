# Idempotent retries for external effects

Last verified: 2026-12-10

Read when a change calls a payment, email, webhook, queue consumer or any API whose effect must happen once.

## Design checklist

1. **Key from the intent, not the attempt.** Stable across retries of one intent, different across intents. Good:
   a key the client generates once and reuses on retry; `charge:v1:<order id>` from an immutable id. Bad: a random
   id per attempt (every retry is a new effect); `<user>:<amount>` (two legitimate equal charges collapse); id plus
   timestamp (same as random). The key comes from the client or the initiating event, never from the layer that
   retries.
2. **Claim atomically.** Insert the key with state `in_progress` and a request fingerprint under a unique
   constraint; the constraint picks the winner. A "check if seen, then act" sequence lets two concurrent retries both
   act.
3. **Same key, different payload fails loudly.** Compare the stored fingerprint; reject the mismatch instead of
   replaying the old response.
4. **Decide what an in-flight duplicate gets:** reject with a conflict (simplest), wait with a bound, or return a
   pending status with a status URL for long effects. Do not let the second caller through because the first "seems
   stuck"; that is when duplicating costs most.
5. **Three outcomes.** Success, failure, unknown. A timeout is unknown. Record the intent before calling out, so a
   crash between call and response leaves evidence for a reconciler instead of a silent retry.
6. **Pass the key downstream** when the provider supports one, so the provider deduplicates too.
7. **Retention from the longest redelivery path**, not from storage cost: dead-letter replays, manual reprocessing,
   provider dispute windows. A 24-hour key behind a 7-day dead-letter queue is a duplicate waiting to happen.
8. **Consumers are idempotent too.** At-least-once delivery means every queue or webhook consumer dedupes on the
   event id, inside the same transaction as its effect.

## Tests to name in the risk table

- "two concurrent requests with one key produce one effect"
- "same key with different payload is rejected"
- "retry after timeout does not duplicate the effect" (simulate the provider applying the effect then timing out)
- "redelivered event after key retention window" (proves the TTL choice)

## HTTP header standard status

The IETF HTTPAPI working group draft "The Idempotency-Key HTTP Header Field"
(draft-ietf-httpapi-idempotency-key-header) was version 09, an active Internet-Draft and not an RFC, when checked.
It says a resource that detects key reuse with a different payload via fingerprints should answer 422, and a
concurrent request with a key still in flight should get 409. Treat it as a draft: the API's own documented contract
wins.

## Sources

- https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/

## Not verified

- Whether the draft's status codes or header name change before any RFC is published.
- Provider-specific key retention windows (payment and messaging providers differ); read the provider's docs for the
  one in use.
