# Ecosystem controls for dependency intake

Last verified: 2026-12-10

Per-ecosystem settings that implement the policies in `SKILL.md`: a frozen install that fails instead of rewriting
the lockfile, lifecycle scripts denied by default and allowed per package, a release-age gate, and signature or
checksum verification. Setting names change between major versions: confirm the version the project pins (manifest
field, lockfile header, CI image) before applying anything here, and prefer that version's own docs when they differ.

## Contents

- Background: why invented package names matter
- npm
- pnpm
- Yarn (Berry)
- Python: pip and uv
- Rust: Cargo
- Go modules
- GitHub Actions
- Container images
- Update bots: release-age wait
- Licenses and project health
- Not verified

## Background: why invented package names matter

Spracklen et al., "We Have a Package for You!" (USENIX Security 2025): across 16 code-generating models and 576,000
samples, hallucinated package names were at least 5.2% of recommendations for commercial models and at least 21.7%
for open models, with 205,474 unique invented names. An attacker who registers such a name gets code execution on
whoever installs it. https://arxiv.org/abs/2406.10279

## npm

- Current major is 12 (docs for v12.2.3 marked latest; v11 docs marked legacy).
  https://docs.npmjs.com/cli/v12/using-npm/config
- Install scripts: `allowScripts` in `package.json` (or `.npmrc`) is the project-wide allow-list. Without it,
  unreviewed dependency scripts are blocked with a warning; `strict-allow-scripts=true` turns that into a failed
  install. The `allow-scripts` CLI option is for one-off and global contexts and is an error in project-scoped
  installs. `ignore-scripts=true` skips all package scripts. Same options exist in v11 docs.
  https://docs.npmjs.com/cli/v11/using-npm/config
- Git dependencies: `allow-git` defaults to `none` as of npm 12 (`all` in v11); `root` allows only git deps declared
  in your own manifest.
- Age gate: `min-release-age` (days; default off). `before` (a date) wins if both are set in the same source. When the
  gate blocks an audit fix, npm keeps the vulnerable version, warns and exits non-zero: decide explicitly.
- Signatures: `npm audit signatures` verifies registry signatures and provenance attestations of installed packages.
- Forced fix: `npm audit fix --force` may install versions outside declared ranges, including semver majors; it
  needs a person's decision, never an automatic run. https://docs.npmjs.com/cli/v12/commands/npm-audit

## pnpm

pnpm.io settings docs as of 2026-12-10 (v11+ behavior). The pages show no version selector; they mention features up
to v12.29 and refer to pnpm 13. Pinned pnpm 10 projects use the older settings.

- Build scripts: `allowBuilds` maps package matchers to `true`/`false`; unlisted packages are unreviewed.
  `strictDepBuilds` defaults to `true`, so an unreviewed build fails the install. `dangerouslyAllowAllBuilds`
  (default `false`) runs everything; treat setting it as a finding. Git and tarball packages need a URL or path key.
  `onlyBuiltDependencies` and related settings were removed in v11 and replaced by `allowBuilds`.
  https://pnpm.io/settings/build
- Age gate: `minimumReleaseAge` in minutes, applies to transitive deps; the docs list a default of 1440.
  `minimumReleaseAgeExclude` exempts names or versions; `minimumReleaseAgeStrict` (true when the age is set
  explicitly) fails resolution if no version is old enough. https://pnpm.io/settings/dependency-resolution

## Yarn (Berry)

https://yarnpkg.com/configuration/yarnrc (master docs, 4.19.0-dev). The defaults below are the ones those docs show;
they changed between 4.x minors, so check the docs or changelog for the Yarn version the project pins.

- `enableScripts`: master docs default `false`, meaning third-party postinstall scripts do not run; workspace scripts
  do. Re-enable per package through `dependenciesMeta`.
- Age gate: `npmMinimalAgeGate`, master docs default `1w`. `npmPreapprovedPackages` exempts packages from all gates;
  every entry there deserves a reason.

## Python: pip and uv

- pip hash-checking mode (`--require-hashes`, or any `--hash` in the requirements file) requires pinned versions and
  hashes for every requirement and dependency. Pair it with wheel-only installs where possible: building a source
  distribution runs code from the distribution. https://pip.pypa.io/en/stable/topics/secure-installs/
- uv `exclude-newer` limits candidates to files uploaded before a cutoff; accepts RFC 3339 timestamps or durations
  such as `7 days` / `P7D`. `exclude-newer-package` sets per-package cutoffs or exemptions.
  https://docs.astral.sh/uv/reference/settings/

## Rust: Cargo

- `--locked` fails if `Cargo.lock` is missing or would change; `--frozen` is `--locked` plus `--offline`.
  https://doc.rust-lang.org/cargo/commands/cargo-build.html
- A dependency's `build.rs` is a full program that Cargo compiles and runs before building that crate: review it like
  an install script. https://doc.rust-lang.org/cargo/reference/build-scripts.html

## Go modules

https://go.dev/ref/mod

- Since Go 1.16 the go command behaves as `-mod=readonly` by default: it reports an error instead of rewriting
  `go.mod`. The exception: if `go.mod` says `go 1.14` or higher and a `vendor` directory exists, it acts as
  `-mod=vendor`.
- The checksum database (`sum.golang.org`, a transparent log) guarantees a version's content does not change even if
  the tag moves. `GONOSUMDB` (defaults to `GOPRIVATE`) exempts module prefixes; `GOSUMDB=off` disables the check and
  is a red flag in CI.
- `go mod verify` checks that cached module downloads are unchanged since download; it does not use `go.sum` to
  verify module content, so it complements the checksum database rather than replacing it.
- Module download has no install-script hook, but since Go 1.21 a `go` or `toolchain` line newer than the local
  toolchain makes the go command run that toolchain, downloading it if it is not on `PATH` (`GOTOOLCHAIN=auto`, the
  default; downloads are checked against the checksum database). `GOTOOLCHAIN=local` turns this off and rejects
  modules that need a newer toolchain. cgo dependencies compile C code at build time.
  https://go.dev/doc/toolchain
- Reachability: `govulncheck` reports only vulnerabilities in functions your code transitively calls (call-graph,
  symbol-level analysis). https://go.dev/doc/security/vuln/

## GitHub Actions

- Pin third-party actions to a full commit SHA, and confirm the SHA belongs to the action's repository, not a fork.
  Tags are acceptable only for creators you trust, since a tag can be moved. Dependabot does not raise vulnerability
  alerts for SHA-pinned actions, so pair pins with version-update PRs.
  https://docs.github.com/en/actions/reference/security/secure-use
- Workflow dependency lockfiles (`.github/workflows/actions.lock`) record the exact commit of every action, including
  transitive ones, and verify source repository identity at run time; GitHub calls this the strongest protection and
  says it supersedes SHA pinning. The file is machine-generated; do not hand-edit it.
  https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles

## Container images

Tags are mutable; `image@sha256:...` guarantees the same image but opts out of automatic fixes, so pair digests with
an update bot that proposes new digests. https://docs.docker.com/build/building/best-practices/

## Update bots: release-age wait

- Dependabot applies a 3-day cooldown to version updates by default; `cooldown` keys `default-days`,
  `semver-major-days`, `semver-minor-days`, `semver-patch-days`, `include`, `exclude`. Cooldown never delays security
  updates. https://docs.github.com/en/code-security/dependabot/working-with-dependabot/dependabot-options-reference
- Renovate has a `minimumReleaseAge` option with related behaviour settings.
  https://docs.renovatebot.com/configuration-options/

## Licenses and project health

- No license means no permission to use, modify or share, even if the code is publicly visible.
  https://choosealicense.com/no-permission/
- OpenSSF Scorecard automates health signals such as Maintained, Pinned-Dependencies, Dangerous-Workflow and
  Signed-Releases; use it as input to step 3 of the gate, not as a verdict. https://scorecard.dev/

## Not verified

- The version in which each npm, pnpm and Yarn setting above was introduced, and whether npm 12 "blocked with a
  warning" means the script is skipped or merely reported (the docs page does not say "skipped").
- Renovate `minimumReleaseAge` default value and whether it replaced the older `stabilityDays`.
- Whether GitHub workflow dependency lockfiles are generally available or in preview, and their plan requirements.
- That most malicious registry releases are removed within a few days of publication (commonly stated; no primary
  measurement read). The release-age wait in `SKILL.md` rests on the vendors adding these gates, not on a measured rate.
- Whether `npm audit signatures` and `pnpm audit signatures` behave the same.
- Equivalent script and age-gate controls for Maven, Gradle, NuGet, RubyGems, Composer and Bun.
- That attackers actively register package names that models hallucinate (observed incidents). Spracklen et al.
  measure the hallucination rate and show the attack is possible; no primary report of in-the-wild registrations was
  read.
- Whether release-age gates apply to git and tarball dependencies, per manager (npm v12 docs suggest
  `min-release-age` still applies while preparing git dependencies; not confirmed for the others).
- The pnpm major in which `minimumReleaseAge` defaulted to 1440 and `strictDepBuilds` to `true`.
- Per-release defaults of `enableScripts` and `npmMinimalAgeGate` across Yarn 4.x (reported 3d at 4.10, 1d for new
  projects in 4.15, 1w in master docs; from release notes found through search, not read in full).
- Symbol-level reachability checkers for ecosystems other than Go (for example npm, PyPI, Cargo): which exist and how
  precise they are.
