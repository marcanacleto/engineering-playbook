# Secrets and security-relevant configuration

Last verified: 2026-12-14

Read when a change adds or moves a secret (API key, signing key, database password, token, private key), adds an
environment variable or config value that changes security behavior, or touches how configuration is loaded.

## Decision table for a new secret

| Question | Choose | Red flag in the diff |
|---|---|---|
| Where does it live? | A secrets manager or the platform's secret store, scoped to the one workload and environment that needs it | Literal value in source, config, test fixture, `.env` committed, `ENV`/`ARG` in an image, a client bundle |
| How does it reach the process? | Injected at deploy or run time; file mount or direct fetch from the store preferred; environment variables only as a fallback, knowing they reach child processes, crash dumps, diagnostic logs and process listings | Secret passed on a command line or baked into a build artifact |
| What if it is missing? | Fail at startup with a message naming the variable, never its value | Fallback to an example value, a development default, or skipping the check that uses it |
| Who can read it? | Least privilege per workload and per operation; separate values per environment; restricted or scoped provider keys | One shared admin key across services and environments |
| Can it leak through logs? | Never log it; mask at the logging sink; also mask connection strings, tokens and URL userinfo | Logging the full config object, request headers or an HTTP client's debug output |
| How is it rotated? | Automated rotation with an overlap window where the consumer accepts old and new; short-lived dynamic credentials where the backing service supports them | Rotation that needs a code change or a coordinated restart |
| What if it leaks? | Revoke first, then rotate, then remove from code and logs; check access logs for use | Deleting the commit and calling it done (history and clones keep it) |
| How is it detected? | Detection at the developer level (pre-commit or IDE), with more than one tool; CI scanning as well (derived, see Not verified) | No scanning, or scanning only after merge |

## Security-relevant configuration: fail closed

Treat these as security changes even when the diff looks like configuration. Each row is a derived rule (see Not
verified) unless a source is named. Pattern-level misconfigurations (TLS verification off, debug on, permissive CORS,
missing cookie flags, literal credentials) are left to scanners and review tools, which match them by pattern; this
table covers defaults they cannot infer from the code.

| Setting | Safe default to write | Red flag |
|---|---|---|
| Feature flags guarding a security control | Default to the protected state when the flag service is unreachable | Default to "control off" on lookup failure |
| Signature, auth or rate-limit toggles | No switch to disable in production builds | An env var that turns verification off |
| Example or sample config | Placeholders that cannot work (`<set me>`) | Real-looking keys that the app accepts |

## Generated credentials

Do not generate realistic-looking credentials as examples or defaults; code completion tools have been shown to emit
memorized credentials (Huang et al., FSE 2024), so a plausible key in generated code is a finding to check, not a
placeholder to trust.

## Sources

- OWASP Secrets Management Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html
- OWASP Logging Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html
- CWE-798 Use of Hard-coded Credentials (CWE 5.0, 2026-10-28): https://cwe.mitre.org/data/definitions/798.html
- CWE-532 Insertion of Sensitive Information into Log File (CWE 5.0, 2026-10-28): https://cwe.mitre.org/data/definitions/532.html
- Stripe, set up events (keys and endpoint secrets not in source or client code; secrets vault, else environment variables): https://docs.stripe.com/events/set-up-events
- GitHub, validating webhook deliveries (do not hard-code or commit the webhook secret): https://docs.github.com/en/webhooks/using-webhooks/validating-webhook-deliveries
- Huang et al., "Your Code Secret Belongs to Me: Neural Code Completion Tools Can Memorize Hard-Coded Credentials", FSE 2024 (DOI 10.1145/3660818): https://arxiv.org/abs/2309.07639

## Not verified

- The rows in "Security-relevant configuration: fail closed" are derived engineering rules, not statements read in
  the sources above; adjust to the framework's own security guidance.
- CI-stage secret scanning is a derived rule; the OWASP sheet recommends developer-level detection (pre-commit or
  IDE) and more than one tool, and does not explicitly name CI pipeline scanning.
- Vendor reports linking AI assistant use to higher secret leak rates are correlational and their methodology was not
  read; they are not cited as evidence here.
- CWE-798 is not in the 2025 CWE Top 25; no ranking claim is made for it.
- Huang et al.'s FSE 2024 acceptance is taken from the arXiv record; the proceedings page was not read.
