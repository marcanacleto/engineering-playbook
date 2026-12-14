# Idempotent retries for external effects

Last verified: 2026-12-14

Read when a change calls a payment, email, webhook, queue consumer or any API whose effect must happen once, or
consumes events that a provider may redeliver.

## Design checklist

1. **Key from the intent, not the attempt.** Stable across retries of one intent, different across intents. Good: a key
   the client generates once and reuses on retry; a versioned charge key built from the immutable order id; the
   provider's event or delivery id for consumers. Bad: a random id per attempt (every retry is a new effect); user plus
   amount (two legitimate equal charges collapse); id plus timestamp (same as random). The key comes from the client or
   the initiating event, never from the layer that retries. Store and look up the key together with the authenticated
   account or tenant id, so a key never matches across callers; otherwise a second caller sending the same key and
   payload gets the first caller's stored response (tenant scoping in general: access-control-design, if available).
2. **Claim atomically.** Insert the key with an in-progress state and a request fingerprint under a unique constraint;
   the constraint picks the winner. A "check if seen, then act" sequence lets two concurrent retries both act.
3. **Same key, different payload fails loudly.** Compare the stored fingerprint; reject the mismatch instead of
   replaying the old response.
4. **Decide what an in-flight duplicate gets:** reject with a conflict (simplest), wait with a bound, or return a
   pending status with a status URL for long effects. Do not let the second caller through because the first "seems
   stuck"; that is when duplicating costs most.
5. **Three outcomes.** Success, failure, unknown. A timeout is unknown. Record the intent before calling out, so a
   crash between call and response leaves evidence for a reconciler instead of a silent retry.
6. **Pass the key downstream** when the provider supports one, so the provider deduplicates too.
7. **Retention from the longest redelivery path**, not from storage cost: provider automatic retries, manual
   resends, backlog replays from an events API, dead-letter replays, dispute windows. A 24-hour key behind a 7-day
   dead-letter queue is a duplicate waiting to happen.
8. **Consumers are idempotent too.** At-least-once delivery means every queue or webhook consumer dedupes on the event
   id, inside the same transaction as its effect. When a provider can emit two distinct events for one change, object
   id plus event type dedupes only event types that happen once per object (paid, created, deleted). For repeatable
   types such as update events, dedupe on the event id only and re-fetch the object's current state, or compare its
   version or timestamp, before acting.
9. **Shared store.** The dedupe table or key store is shared by every instance and worker; an in-process set is not.

## Decision table: what the second request gets

| Situation | Response | Note |
|---|---|---|
| Key unseen | Claim and execute | Claim and effect in one transaction where the effect is local |
| Key completed, same fingerprint | Replay the stored result | Do not execute again |
| Key completed, different fingerprint | Reject (the draft below suggests 422) | Signals a client bug or key reuse |
| Key in flight | Reject (the draft below suggests 409) or return pending | Never execute concurrently |
| Key expired from the store, effect already happened | Duplicate risk | Retention was shorter than the redelivery path; fix retention |
| Outcome unknown (timeout, crash) | Reconcile against the provider before retrying | Query by your key or reference where the provider allows |

## Tests to name in the risk table

- "two concurrent requests with one key produce one effect"
- "same key with different payload is rejected"
- "the same key from two accounts gives two independent effects and never replays the other account's response"
- "two distinct update events for one object are both applied"
- "retry after timeout does not duplicate the effect" (simulate the provider applying the effect, then timing out)
- "redelivered event after the longest retry window is still deduplicated" (proves the retention choice)

## Provider and standard facts

- The IETF HTTPAPI working group draft "The Idempotency-Key HTTP Header Field"
  (draft-ietf-httpapi-idempotency-key-header) was version 09, dated 2026-11-21 and expiring 2027-05-25, an active
  Internet-Draft on the Standards Track and not an RFC. It suggests 422 when a key is reused with a different payload
  and 409 for a concurrent request whose key is still in flight. The API's own documented contract wins over the
  draft.
- Stripe retries undelivered webhook events for up to three days in live mode (sandbox: three tries over a few
  hours); an event can be resent manually from the Dashboard for up to 15 days after it was created; the Retrieve and
  List Events APIs return full events from the past 30 days, which teams use to reprocess a backlog. Size key
  retention to the longest of these paths you use. Stripe says endpoints can receive the same event more than once
  and that two separate Event objects can be generated for one change (it suggests deduping on the id of the
  object the event carries plus the event type; see checklist item 8 for when that is safe).
- The Standard Webhooks specification keeps the message id stable across retries and suggests it as the idempotency
  key; its example retry schedule spans about three days, while its example dedupe store keeps ids for about five
  minutes. Size the store to the retry window, not to that example.

## Sources

- https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/
- https://docs.stripe.com/events/manage-webhook-endpoints
- https://docs.stripe.com/events/how-events-work
- https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md

## Not verified

- Whether the draft's status codes or header name change before any RFC is published.
- Retry windows of providers other than Stripe; read the docs of the provider in use.
- Whether a given payment provider deduplicates on a client-supplied key and for how long; check its API reference.
