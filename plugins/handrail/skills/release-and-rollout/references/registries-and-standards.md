# Registries and standards for releases

Last verified: 2026-12-10

Read this before choosing between yank, deprecate and unpublish, before writing a deprecation notice for an HTTP
API, or when a versioning or changelog question depends on the exact wording of a standard. Facts below are
paraphrased from the primary sources listed with each section; re-check them when this date is more than 90 days old.

## Semantic Versioning 2.0.0

Source: https://semver.org/

- A released version's contents are immutable; any change needs a new version (item 3).
- Major version 0 is initial development: anything may change and the public API is not stable (item 4). The FAQ
  suggests starting at 0.1.0 and bumping MINOR per release during that phase.
- 1.0.0 defines the public API (item 5).
- PATCH: backward-compatible bug fixes only (item 6).
- MINOR: backward-compatible additions, and also when any public API item is marked deprecated; it may include
  substantial internal improvements (item 7).
- MAJOR: any backward-incompatible change to the public API (item 8).
- Pre-release identifiers follow a hyphen and rank below the normal version; build metadata follows a plus sign and
  is ignored for precedence (items 9 to 11).
- FAQ, accidental breaking change in a MINOR: fix it, release a new MINOR that restores compatibility, do not modify
  the released version, document the bad version and inform users.
- FAQ, deprecation: document it, ship it in a MINOR, and have at least one MINOR containing the deprecation before
  the MAJOR that removes it.
- FAQ, updating your own dependencies without changing the public API is backward compatible.

## Keep a Changelog 1.1.0

Source: https://keepachangelog.com/en/1.1.0/

- Sections: Added, Changed, Deprecated, Removed, Fixed, Security.
- An Unreleased section at the top collects upcoming changes and becomes the new version's section at release.
- Newest version first, every version listed, each with an ISO 8601 date (YYYY-MM-DD).
- A pulled release stays listed, marked `[YANKED]` after the date.
- Named bad practices: dumping commit logs, hiding deprecations and breaking changes, ambiguous dates, omitting
  significant changes.

## Git tags

Source: https://git-scm.com/docs/git-tag

- Annotated tags (with tagger, date, message and optional signature) are meant for releases; lightweight tags are for
  private or temporary labels, and some commands ignore them by default.
- Re-tagging: if a wrong tag may already have been seen by others, the documented sane choice is a new tag name;
  force-replacing a published tag requires every consumer to delete and re-fetch it, and git will not update it for
  them.

## Registry behaviors: yank, deprecate, unpublish

| Registry | Unpublish / delete | Yank or deprecate | Version number reuse | Source |
|---|---|---|---|---|
| npm | Allowed within 72 hours if no public package depends on it; after that only with no dependents, under 300 downloads in the last week and a single owner | Deprecate a package or a version with a message; it stays installable and users see a warning | Never, even after unpublish | https://docs.npmjs.com/policies/unpublish |
| PyPI and Python installers (PEP 592, Final) | The PEP's motivation notes that deleting a file breaks users pinned to it; yanking is the non-destructive alternative (PyPI docs) | Yanked files stay available. Installers are required to skip them when a non-yanked version satisfies the constraint, may refuse them even when nothing else fits, may use them for an exact `==` (no wildcard) or `===` pin or a lock file that names them, and should warn | Not stated in the PEP | https://peps.python.org/pep-0592/ and https://docs.pypi.org/project-management/yanking/ |
| crates.io (Cargo) | `cargo yank` does not delete. crates.io allows crate deletion only in narrow cases (RFC 3660: within 72 hours of publishing, or a single owner, no reverse dependencies and under 100 downloads per month since publication) | Yank keeps the data downloadable, does not affect existing lockfiles, removes the version from new resolution (error if nothing else fits) and can be undone | Never; a published version can never be overwritten (Cargo Book, publishing) | https://doc.rust-lang.org/cargo/commands/cargo-yank.html, https://doc.rust-lang.org/cargo/reference/publishing.html and https://rust-lang.github.io/rfcs/3660-crates-io-crate-deletions.html |

PEP 592's abstract points to the Simple Repository API specification on packaging.python.org as the current canonical
source for the repository API; the yank rules above are as stated in the PEP.

Consequences for the procedure:
- Prefer roll-forward with a fixing version plus yank or deprecate. Unpublishing breaks pinned consumers and, on npm,
  burns the number anyway.
- Yank does not un-leak anything: a release that exposed a credential needs the credential revoked and rotated, not
  just the version yanked (the Cargo page says the same).

## HTTP deprecation signals

- RFC 9745, The Deprecation HTTP Response Header Field (Standards Track, March 2025):
  https://www.rfc-editor.org/rfc/rfc9745.html. The value is a Structured Field date, past (already deprecated) or
  future (planned). A `Link` header with relation `deprecation` points to the deprecation or migration
  documentation.
- Per RFC 9745, Sunset can accompany Deprecation to give the expected end of the resource, and the Sunset time is
  required not to be earlier than the Deprecation time; if it is, the client developer is told to ask the resource
  owner for clarification. RFC 9745 notes that Sunset uses a different date format for historical reasons.
- RFC 8594, The Sunset HTTP Header Field (Informational, not Standards Track, May 2019):
  https://www.rfc-editor.org/info/rfc8594 and https://www.rfc-editor.org/rfc/rfc8594.html. It defines the Sunset
  value as an HTTP-date (for example `Sat, 31 Dec 2018 23:59:59 GMT`), unlike the Structured Field date that
  Deprecation uses.

## Hyrum's Law

Source: https://www.hyrumslaw.com/

With enough users, every observable behavior of an interface will be depended on by someone, whatever the contract
says. Attributed to Hyrum Wright; named and popularized by Titus Winters.

## Not verified

- Yank, deprecate and unpublish behavior on RubyGems, Maven Central, NuGet, Packagist, Go module proxy and container
  registries: not checked; read the registry's own policy before acting.
- Whether PyPI allows re-uploading a file name or version after deletion (commonly stated that it does not; not
  confirmed from a primary source in this pass).
- Whether RFC 8594 has been updated or obsoleted since publication: not checked.
- The current crates.io deletion thresholds on the live crates.io policy page (only RFC 3660 was read), and whether a
  deleted crate name can be reused (RFC 3660 lists this as an unresolved question).
- Immutable-release features of code hosting platforms (protected tags, immutable releases): not checked.
