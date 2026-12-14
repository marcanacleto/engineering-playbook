# Webhooks, server-side fetches and uploads

Last verified: 2026-12-14

Read when writing a webhook or callback receiver, any server-side request to a URL a user, tenant or document can
influence, or any file upload or archive extraction.

Contents: 1. Inbound webhooks. 2. Server-side fetches (SSRF). 3. Uploads and archives. 4. Why these triggers.
Sources. Not verified.

## 1. Inbound webhooks

| Decision | Choose | Avoid |
|---|---|---|
| Who sent it | Verify with the provider's SDK verifier, or recompute the HMAC over the provider's documented signed content (the raw body bytes, plus the message id and timestamp where the scheme signs them), before any parsing | Verifying a re-serialized JSON object; IP allowlist as the only check |
| Comparison | The language's constant-time comparison function | Plain equality on signature strings |
| Replay | If the provider signs a timestamp, reject outside a short window; always dedupe on the delivery or event id | Treating a valid signature as proof the event is new |
| Secret missing or empty at runtime | Reject every request and fail the health check | "Skip verification in this environment" branches |
| Rotation | Accept any one of several valid signatures during the overlap window | Hard cut-over that drops in-flight deliveries |
| Order of work | Verify, dedupe, persist or enqueue, return 2xx fast; heavy work async | Long synchronous work that times out and triggers redelivery |
| Trust in content | Treat the payload as a notification; re-fetch the object from the provider API before money or access changes | Granting access or marking paid from payload fields alone |
| Framework | Mount the raw-body reader on the webhook route before any JSON middleware; exempt only that route from CSRF | Disabling CSRF or auth globally to make the webhook work |

Provider facts checked on the verification date:
- GitHub signs with HMAC-SHA256 in its signature header (value prefixed with the algorithm name), computed from the
  secret and the payload; its docs say to compare in constant time and not to hard-code or commit the secret. The
  validation page describes no signed timestamp. GitHub's best-practices page says to use the delivery id header to
  make each delivery unique, that a redelivery you request keeps the same delivery id, and to respond 2xx within 10
  seconds; it describes redelivery as something you request, not an automatic retry.
- Stripe verifies its signature header against the raw body (frameworks that re-serialize the body break
  verification), retries undelivered events for up to three days in live mode (sandbox: three tries over a few
  hours), allows a manual resend for up to 15 days after the event was created, can deliver the same event more than
  once and can emit two separate Event objects for one change; a rolled signing secret can stay valid for up to 7
  days, with one signature per active secret. It says snapshot payloads can be stale and to fetch the latest object
  before critical actions.
- The Standard Webhooks specification signs message id, timestamp and body together, keeps the message id stable
  across retries, asks consumers to check the timestamp window, sends multiple signatures during key rotation, and
  gives an example retry schedule spanning about three days.

## 2. Server-side fetches (SSRF)

| Situation | Control |
|---|---|
| Destinations are a known set | Exact-match allowlist of hosts (lowercased, no substring or suffix match); build the URL from validated parts instead of accepting a full URL |
| Any public host is legitimate (link preview, import, customer webhook targets) | Resolve the name, reject loopback, private, link-local, unique-local, multicast and other special-purpose ranges for every returned address, after normalizing IPv4-mapped and NAT64 IPv6; connect to the validated IP, keeping the hostname for Host, SNI and certificate checks; apply the same check to retries and fallbacks |
| Redirects | Disable automatic following; if a redirect is needed, validate each hop as a new request |
| Runs on a cloud VM or container with a metadata service | Require token-based metadata access (AWS: IMDSv2 with IMDSv1 disabled); block metadata addresses at the egress layer |
| Defense in depth | Egress through a filtering proxy or a network segment that cannot reach internal services; response size, time and content-type caps |
| Your service sends webhooks to customer URLs | All of the above; Standard Webhooks recommends a filtering proxy that blocks internal addresses and workers in a subnet without internal access |

Deny-lists are a fallback, not a design: OWASP calls them bypass-prone. Parse addresses with a vetted library; do
not hand-roll regexes over address strings.

AWS facts: IMDSv2 requires a session token obtained with a PUT; with token use set to required, requests without a
valid token get 401; PUT requests carrying a forwarded-for proxy header are rejected. The PUT response hop limit is 1
by default, but an AMI flagged as supporting only the token-based version sets it to 2, and launch parameters and
account-level defaults take precedence over the AMI; check the instance's effective PUT response hop limit, since a
limit of 2 lets containers on the host reach the metadata service. The metadata service has a fixed link-local IPv4
address and an IPv6 address on supported instances.

## 3. Uploads and archives

| Decision | Choose |
|---|---|
| Allowed types | Extension allowlist checked after decoding the name; guard double extensions, null bytes, case tricks, and colons (NTFS streams) |
| Type evidence | Content-Type is client-supplied, a hint only; check the file signature, and do not rely on it alone |
| Stored name | Generated by the application (for example a UUID); keep the user's name only as display metadata after length and character limits |
| Size | Limit at the proxy and in the app; for archives, cap decompressed size and entry count, and check each entry path stays under the target directory |
| Location | Separate host or bucket preferred; otherwise outside the webroot; no per-directory config overrides in upload directories; least-privilege file permissions |
| Content | Re-encode images to strip metadata; content disarm and reconstruct or malware scanning for documents where available; avoid accepting ZIP at all when the feature does not need it |

Who may upload is an authorization decision (access-control-design, if available); keep CSRF protection on the upload
endpoint.

## 4. Why these triggers

- In the CWE Top 25 for 2025, path traversal (CWE-22) ranks 6, unrestricted upload of dangerous file types
  (CWE-434) ranks 12, missing authentication for a critical function (CWE-306) ranks 21, and SSRF (CWE-918) ranks 22.
- BaxBench (arXiv 2502.11844, a preprint) found end-to-end exploits succeeded on about half of the functionally
  correct backends generated by the models it tested, with path traversal and resource exhaustion among the higher
  per-scenario rates. These rates belong to that benchmark and those models; they do not transfer to other settings.

## Sources

- GitHub, validating webhook deliveries: https://docs.github.com/en/webhooks/using-webhooks/validating-webhook-deliveries
- GitHub, best practices for using webhooks: https://docs.github.com/en/webhooks/using-webhooks/best-practices-for-using-webhooks
- Stripe, manage webhook endpoints: https://docs.stripe.com/events/manage-webhook-endpoints
- Stripe, set up events: https://docs.stripe.com/events/set-up-events
- Stripe, how events work (retries, manual resend, event retention): https://docs.stripe.com/events/how-events-work
- Standard Webhooks specification: https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md
- OWASP SSRF Prevention Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html
- AWS, use the Instance Metadata Service: https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html
- AWS, configure instance metadata options (hop limit precedence): https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-options.html
- OWASP File Upload Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html
- CWE Top 25, 2025: https://cwe.mitre.org/top25/archive/2025/2025_cwe_top25.html
- BaxBench: https://arxiv.org/abs/2502.11844

## Not verified

- Stripe's default signature timestamp tolerance (the pages read did not state a number); use the SDK default.
- The publication date of the 2025 CWE Top 25 (the page shows only "last updated" 2025-12-15).
- BaxBench's venue and per-CWE rates for current frontier models.
- GCP and Azure metadata-service hardening options; read the provider's own documentation.
- Whether Standard Webhooks is adopted by the provider in use; check that provider's docs.
