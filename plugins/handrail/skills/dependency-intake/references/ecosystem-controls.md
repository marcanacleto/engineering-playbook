# Ecosystem controls for dependency intake

Last verified: 2026-12-10

Per-ecosystem controls that implement the policies in this skill: a frozen-lockfile restore that fails instead of
rewriting the lockfile, lifecycle scripts denied by default and allowed per package, a release-age gate, and signature
or checksum verification. Setting names change between major versions: confirm the version the project pins (manifest
field, lockfile header, CI image) before applying anything here, and prefer that version's own docs when they differ.
JavaScript has three common package managers with different settings; they are told apart below by the client that
ships with Node.js, the content-addressable-store client, and the Berry-line client (4.x).

## Contents

- Background: why invented package names matter
- JavaScript: the client that ships with Node.js
- JavaScript: the content-addressable-store client
- JavaScript: the Berry-line client (4.x)
- Python: the standard client and the Astral resolver
- Rust
- Go
- GitHub Actions
- Container images
- Update bots: release-age wait
- Licenses and project health
- Not verified

## Background: why invented package names matter

Spracklen et al., "We Have a Package for You!" (USENIX Security 2025): across 16 code-generating models and 576,000
samples, hallucinated package names were at least 5.2% of recommendations for commercial models and at least 21.7%
for open models, with 205,474 unique invented names. An attacker who registers such a name gets code execution on
whoever adds it. https://arxiv.org/abs/2406.10279

## JavaScript: the client that ships with Node.js

- Current major is 12 (docs for v12.2.3 marked latest; v11 docs marked legacy).
  https://docs.npmjs.com/cli/v12/using-npm/config
- Lifecycle scripts: look for a project-wide script allow-list in the package manifest or the registry client
  configuration file. Without it, unreviewed dependency scripts are blocked with a warning; the strict allow-list
  setting turns that into a failed dependency setup (safe default: strict on). The command-line allow-list option is
  for one-off and global contexts and is an error in project-scoped runs. A separate setting skips all package
  scripts. The same options exist in the v11 docs. https://docs.npmjs.com/cli/v11/using-npm/config
- Git dependencies: the git-dependency setting allows none by default as of v12 (all in v11); a middle value allows
  only git dependencies declared in your own manifest.
- Age gate: a minimum release age in days (default off); a fixed cutoff date wins if both are set in the same source.
  When the gate blocks an audit fix, the client keeps the vulnerable version, warns and exits non-zero: decide
  explicitly.
- Signatures: the audit signature check verifies registry signatures and provenance attestations of the packages
  present in the project.
- Forced fix: a forced audit fix may add versions outside declared ranges, including semver majors; it needs a
  person's decision, never an automatic run. https://docs.npmjs.com/cli/v12/commands/npm-audit

## JavaScript: the content-addressable-store client

Its settings docs as of 2026-12-10 (v11+ behavior). The pages show no version selector; they mention features up to
v12.29 and refer to v13. Projects pinned to v10 use the older settings.

- Build scripts: a per-package build allow-list maps package matchers to allowed or denied; unlisted packages are
  unreviewed. The strict build setting is on by default, so an unreviewed build fails the dependency setup. A setting
  that allows every build (off by default) runs everything; treat turning it on as a finding. Git and tarball packages
  need a URL or path entry. The older built-dependencies list and related settings were removed in v11 and replaced
  by the allow-list. https://pnpm.io/settings/build
- Age gate: a minimum release age in minutes, applied to transitive dependencies; the docs list a default of one day
  (1440 minutes). An exclusion list exempts names or versions; a strict mode (on when the age is set explicitly) fails
  resolution if no version is old enough. https://pnpm.io/settings/dependency-resolution

## JavaScript: the Berry-line client (4.x)

https://yarnpkg.com/configuration/yarnrc (master docs, 4.19.0-dev). The defaults below are the ones those docs show;
they changed between 4.x minors, so check the docs or changelog for the client version the project pins.

- Scripts: the master docs default the script setting to off, meaning third-party postinstall scripts do not run;
  workspace scripts do. Re-enable per package through the per-dependency metadata in the manifest.
- Age gate: a minimal age gate, master docs default one week. A preapproved-packages list exempts packages from all
  gates; every entry there deserves a reason.

## Python: the standard client and the Astral resolver

- The standard client's hash-checking mode (turned on for the run, or by any hash in the requirements file) requires
  pinned versions and hashes for every requirement and dependency. Pair it with wheel-only setups where possible:
  building a source distribution runs code from the distribution.
  https://pip.pypa.io/en/stable/topics/secure-installs/
- The Astral resolver's upload cutoff setting limits candidates to files uploaded before a cutoff; it accepts RFC 3339
  timestamps or durations such as seven days (plain or ISO 8601 form). A per-package variant sets per-package
  cutoffs or exemptions.
  https://docs.astral.sh/uv/reference/settings/

## Rust

- The locked mode fails the build if the Rust lockfile is missing or would change; the frozen mode is locked mode
  plus offline. Use locked mode in CI. https://doc.rust-lang.org/cargo/commands/cargo-build.html
- A dependency's build script is a full program that the Rust build tool compiles and runs before building that crate:
  review it like a lifecycle script. https://doc.rust-lang.org/cargo/reference/build-scripts.html

## Go

https://go.dev/ref/mod

- Since Go 1.16 the Go tool treats the module file as read-only by default: it reports an error instead of rewriting
  it. The exception: if the module file declares Go 1.14 or higher and a vendor directory exists, it builds from the
  vendor directory.
- The public checksum database (a transparent log) guarantees a version's content does not change even if the tag
  moves. The no-checksum-database setting (which defaults to the private-module setting) exempts module prefixes;
  turning the checksum database off disables the check and is a red flag in CI.
- The module verify check confirms that cached module files are unchanged since they were fetched; it does not use the
  checksum file to verify module content, so it complements the checksum database rather than replacing it.
- Fetching a module runs no lifecycle script, but since Go 1.21 a required Go or toolchain version newer than the
  local toolchain makes the Go tool run that toolchain, fetching it if it is not present locally (the automatic
  toolchain mode, the default; fetched toolchains are checked against the checksum database). The local-only
  toolchain mode turns this off and rejects modules that need a newer toolchain. Dependencies that use C interop
  compile C code at build time. https://go.dev/doc/toolchain
- Reachability: the Go vulnerability checker reports only vulnerabilities in functions your code transitively calls
  (call-graph, symbol-level analysis). https://go.dev/doc/security/vuln/

## GitHub Actions

- Pin third-party actions to a full commit SHA, and confirm the SHA belongs to the action's repository, not a fork.
  Tags are acceptable only for creators you trust, since a tag can be moved. Dependabot does not raise vulnerability
  alerts for SHA-pinned actions, so pair pins with version-update PRs.
  https://docs.github.com/en/actions/reference/security/secure-use
- Workflow dependency lockfiles record the exact commit of every action, including transitive ones, and verify source
  repository identity at run time; GitHub calls this the strongest protection and says it supersedes SHA pinning. The
  file is machine-generated; do not hand-edit it.
  https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles

## Container images

Tags are mutable; referencing an image by its content digest guarantees the same image but opts out of automatic
fixes, so pair digests with an update bot that proposes new digests.
https://docs.docker.com/build/building/best-practices/

## Update bots: release-age wait

- Dependabot applies a 3-day cooldown to version updates by default; the cooldown settings take a default wait, a
  separate wait for major, minor and patch updates, and include and exclude lists. Cooldown never delays security
  updates. https://docs.github.com/en/code-security/dependabot/working-with-dependabot/dependabot-options-reference
- Renovate has a minimum release age option with related behaviour settings.
  https://docs.renovatebot.com/configuration-options/

## Licenses and project health

- No license means no permission to use, modify or share, even if the code is publicly visible.
  https://choosealicense.com/no-permission/
- OpenSSF Scorecard automates health signals such as Maintained, Pinned-Dependencies, Dangerous-Workflow and
  Signed-Releases; use it as input to step 3 of the gate, not as a verdict. https://scorecard.dev/

## Not verified

- The version in which each JavaScript client setting above was introduced, and whether "blocked with a warning" in
  the Node.js client v12 means the script is skipped or merely reported (the docs page does not say "skipped").
- Renovate's minimum release age default value and whether it replaced its older stability-days option.
- Whether GitHub workflow dependency lockfiles are generally available or in preview, and their plan requirements.
- That most malicious registry releases are removed within a few days of publication (commonly stated; no primary
  measurement read). The release-age wait in this skill rests on the vendors adding these gates, not on a measured rate.
- Whether the audit signature checks of the Node.js client and the content-addressable-store client behave the
  same.
- Equivalent script and age-gate controls for Java, .NET, Ruby and PHP package managers and for alternative
  JavaScript runtimes.
- That attackers actively register package names that models hallucinate (observed incidents). Spracklen et al.
  measure the hallucination rate and show the attack is possible; no primary report of in-the-wild registrations was
  read.
- Whether release-age gates apply to git and tarball dependencies, per manager (the Node.js client's v12 docs suggest
  the release-age setting still applies while preparing git dependencies; not confirmed for the others).
- The content-addressable-store client major in which the release age defaulted to one day and strict builds to
  on.
- Per-release defaults of the script setting and the age gate across Berry-line 4.x (reported 3d at 4.10, 1d for
  new projects in 4.15, 1w in master docs; from release notes found through search, not read in full).
- Symbol-level reachability checkers for ecosystems other than Go (for example JavaScript, Python, Rust): which exist
  and how precise they are.
