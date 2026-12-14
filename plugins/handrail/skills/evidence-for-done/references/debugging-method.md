# Debugging method for bugs with no evident cause

Last verified: 2026-12-10

Read when: the error does not tell you the cause, a first fix did not hold, the bug is intermittent, or the failure
shows up far from where the bad value was created. For a bug whose cause is obvious from the error, skip this file:
reproduce, fix, prove fail-then-pass and move on.

## Contents

1. Freeze the evidence
2. Reproduce, or classify why you cannot
3. Localize in stages
4. One hypothesis at a time
5. Fix at the source, then guard
6. When to stop and talk to the user

## 1. Freeze the evidence

Before changing anything, record: exact error text and stack, the command or request that triggers it, the commit
you are on, versions of runtime and key dependencies, and relevant configuration (with secrets redacted). Stop other
work on the branch; layering features on top of an unexplained failure makes both harder to attribute.

Production logs and data stay read-only. Pull only what the user approved, prefer aggregates, and keep personal data
out of notes, tests and fixtures.

## 2. Reproduce, or classify why you cannot

A reliable reproduction is the goal of this step; a failing automated test is the best form. If it does not
reproduce, classify before guessing:

| Pattern | What to try |
|---|---|
| Timing | Timestamps at each step, widen the race window deliberately, run under load or in parallel |
| Environment | Diff versions, OS, env vars, locale, timezone, data volume (empty vs populated store), clean CI run |
| Shared state | Run the test alone, then after the suite; bisect the test order to find the polluting test |
| Input-specific | Capture the exact failing input; shrink it until removing anything makes the bug vanish |
| Truly rare | Propose a targeted log or metric on the failure signature for the user to ship (production changes need their approval; no personal data in the signal), document the conditions, report as unresolved |

## 3. Localize in stages

Narrow to a file, then a function, then a line before proposing a repair; staged localization of this kind is what
the Agentless pipeline does before it edits anything (https://arxiv.org/abs/2407.01489).

- **What changed?** Recent commits, dependency or lockfile changes, config and infrastructure changes. If it used to
  work, bisect the history with the narrowest test that shows the failure as the bisect predicate.
- **Which layer?** Client, transport, service, storage, build tooling, external service, or the test itself. Check
  the data at each layer's edge in one run and continue only where it is first wrong; the place a value goes bad,
  not the place it crashes, is where the fix belongs.
- **Reduce.** Remove code, config and input until only the bug remains.

## 4. One hypothesis at a time

This is the hypothesis, experiment, observation loop that AutoSD applies to automated repair
(https://arxiv.org/abs/2304.02195). Write it down: "X causes this because Y; if true, changing Z will make the
failure disappear (or change in this specific way)." Run the smallest experiment that can refute it. One variable
per experiment. If refuted, discard the change before forming the next hypothesis; stacked edits make every later
result ambiguous. Say plainly when you do not understand something instead of continuing to guess.

## 5. Fix at the source, then guard

- Write the regression test from the reproduction; it must fail on the bug's assertion.
- Fix where the bad value or state originates, not only where it crashes.
- If the same bad value could enter through other paths, consider validation at each boundary it crosses; mention
  it as an option rather than expanding the diff unasked.
- For flaky tests, remove the source of nondeterminism (timing assumptions, shared state, order dependence) rather
  than adding retries, which hide the cause.
- Remove temporary instrumentation; keep only signals worth having permanently, with no sensitive data.
- Then return to the main procedure: fail-then-pass proof, wide check, original scenario, report.

If the investigation shows the cause is external (a third-party outage, a platform limit), record what you checked,
add appropriate handling (timeout, clear error, bounded retry for genuinely transient faults) and say that the root
cause is outside the codebase. Treat "no root cause" as provisional and list what was not checked.

## 6. When to stop and talk to the user

These add to the stop reasons in [long-runs-and-handoffs.md](long-runs-and-handoffs.md).

- Several fixes in a row failed (three is a reasonable default), or each fix surfaces a new failure somewhere else:
  the model of the problem is probably wrong. Summarize what was tried and what each result ruled out, and ask
  before another attempt.
- The next experiment needs production access, destructive data operations, secrets or keys, or a change outside the
  repository.
- The reproduction depends on data or environment you cannot see.

## Not verified

- No controlled evidence was found that three failed fixes is the best point to stop; it is a policy default.
- The classification table in section 2 and the stop list in section 6 are practice, not findings from the papers
  above. The papers support staged localization (Agentless) and the hypothesis loop (AutoSD) only.
