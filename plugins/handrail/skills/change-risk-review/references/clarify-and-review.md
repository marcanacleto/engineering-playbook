# Clarifying a risky change and briefing a reviewer

Last verified: 2026-12-10

Read when the request is vague, when you are about to ask more than two questions, or before handing the review to
someone else.

## Why ask at all

The Ambig-SWE study reported up to 74% higher performance for agents that interacted to resolve underspecified
tasks than for non-interactive runs, on underspecified variants of SWE-bench Verified, with a GPT-4o simulated user
holding the full issue. It also reported that models struggle to tell well-specified instructions from
underspecified ones on their own. The gain is attributed to detecting the gap and asking a targeted question.

## Risk-specific ambiguity signals

Ask (with your best guess and the evidence behind it) when the change leaves one of these unstated and the repo
does not answer it:

- Retry count and window: how many attempts, over what period, and who redelivers (queue, provider, client).
- Data classes and actors: which personal, financial or credential fields are stored or sent, and who can read,
  write or trigger the path, with what privilege.
- Failure behavior for money or deletion: refund, retry, compensate, alert, or stop.

Guard against a polite yes: for Must assumptions, ask the user to state the value instead of confirming your guess.

In a non-interactive run (CI, scheduled job), do not guess on Must assumptions: record them as blockers in the review
and stop before the code that depends on them.

## Reviewer contract

- Give the reviewer the artifact (review document, diff or design) and the contract (acceptance criteria, risk
  table), not your conclusion or reasoning, so the reviewer forms an independent view instead of checking yours.
  Keep evidence that contradicts a claim (a caller, a guard, a test) in the artifact.
- Ask for correctness and safety gaps against the criteria; skip style. An unscoped request to find problems always
  finds something.
- Ask for a list of what the reviewer did not judge.
- Classify each finding before acting: contract unclear (fix the criteria first), valid and actionable, trade-off for
  the user to decide, or noise (correct under context the reviewer lacked; consider adding that context).
- Re-running the same reviewer on an unchanged artifact mostly repeats correlated findings; change the artifact, the
  criteria or the reviewer before another cycle. After three cycles with substantive findings, the design is not
  ready; tell the user.

## Sources

- Ambig-SWE, arXiv 2502.13069: https://arxiv.org/abs/2502.13069

## Not verified

- Whether the Ambig-SWE gain holds for current models and for real users rather than a simulated one.
- Whether the reported 74% is a relative or an absolute improvement.
- The venue and acceptance status of the Ambig-SWE paper beyond the arXiv preprint.
- Any controlled measurement that briefing a reviewer without the author's conclusion improves review outcomes for
  coding agents; the reviewer contract above is a working heuristic, not a measured result.
