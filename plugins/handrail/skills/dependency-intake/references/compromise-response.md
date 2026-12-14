# Compromised dependency: response procedure

Last verified: 2026-12-10

Use when a package, action or image you depend on is reported malicious, hijacked or tampered with. The goal is to
answer three questions with evidence: did the bad version reach us, what could it read while it ran, and what is
now clean. The agent investigates and drafts; the user approves every write, rotation and production query.

This is the dependency-specific slice of incident response. NIST SP 800-61 Rev. 3 (April 2025, a CSF 2.0 community
profile that supersedes Rev. 2) frames the wider detection, response and recovery work this procedure plugs into.
https://csrc.nist.gov/pubs/sp/800/61/r3/final

## 1. Freeze (minutes)

- Ask the user to pause automated update merges and scheduled dependency jobs for the affected ecosystem.
- Do not regenerate lockfiles, clear caches or delete build artifacts yet: they are the evidence of what was
  fetched and when.

## 2. Establish exposure

| Question | Where to look (read-only) |
|---|---|
| Which versions are bad, and the publish and removal times | The advisory, the registry page, the maintainer's statement |
| Did any lockfile on any branch resolve to a bad version | Lockfile history for every branch and tag, including release branches |
| Did any build fetch it, and when | CI logs, build caches, artifact metadata, container layer history |
| Did any developer machine fetch it | Ask the team; do not query their machines yourself |
| Is it in a shipped artifact or running service | Artifact manifests, image digests, SBOMs if present |

Exposure window = first fetch of a bad version to the moment every environment is rebuilt clean. If the answer for
any row is "unknown", treat that environment as exposed.

## 3. Map the blast radius

List, for each exposed environment, every secret the setup or runtime process could read: environment variables,
CI secrets in scope for that job, cloud keys on the runner, registry tokens, SSH keys and git tokens on
developer machines, signing keys. Lifecycle-script code runs with the permissions of the user or CI job that set up
the package.

On GitHub Actions, a job can reach repository secrets, organization secrets whose access policy includes the
repository, and the secrets of any environment the job uses. Secrets other than the automatic per-job repository
token are not passed to workflows triggered from forks, and are not available to workflows triggered by Dependabot
events, so those runs narrow the list. https://docs.github.com/en/actions/security-for-github-actions/security-guides/using-secrets-in-github-actions

Production checks only with the user's approval and returning aggregates (which hosts run which digest, counts of
outbound connections to a reported indicator), never records or secret values.

## 4. Hand over rotation

Give the user the rotation list ordered by reach (publish and deploy secrets first, then cloud, then data
stores, then personal tokens). You never request, view or type the old or new values. Rotation before rebuild: a
rebuild with old secrets in scope can leak them again.

## 5. Rebuild clean

- Pin to the last known-good version (or remove the package) in a lockfile reviewed by a person.
- Frozen-lockfile restore with lifecycle scripts denied, from a clean cache, on a fresh runner.
- Rebuild and redeploy every artifact built inside the window; compare digests with the pre-incident build where
  possible.

## 6. Close

- Write down the timeline, the exposure verdict per environment, what rotated and what did not.
- Add the controls that would have stopped it (release-age wait, script allow-list, SHA or digest pinning) as review
  rules.
- If production was affected, this is an incident: run the team's incident process; this procedure covers only the
  dependency side.

## Not verified

- Registry takedown timings and advisory feed latency were not checked; read the registry's own statement during
  the incident.
- Secret-scoping rules for CI systems other than GitHub Actions were not checked; read that platform's own docs.
- NIST SP 800-61 Rev. 3 is cited as the surrounding framework; the six steps here are this skill's own ordering, not
  a sequence that document prescribes.
