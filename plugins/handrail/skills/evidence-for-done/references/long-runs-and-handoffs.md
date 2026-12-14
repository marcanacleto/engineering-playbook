# Long runs, delegation and hand-offs

Last verified: 2026-12-10

Read when: you are working without the user watching, delegating parts of the task to other agents or workers, or
the task will span more than one session.

## Rulings instead of stalls

Ambiguities, conflicts between plan and code, and small plan defects are decisions you can make. Make them, record
each as one line, and keep going:

A ruling line states what you decided, why, and what it costs if wrong, separated by dashes.

List all rulings in the final report so the user can overturn them cheaply. A deviation from the plan without a
ruling line is a decision the user never got to see.

## The five reasons to stop and ask

1. The next step is irreversible or destructive (data deletion, history rewrite, schema drop, force-push).
2. It is security-sensitive (secrets, keys, permissions, auth logic, exposure of personal data).
3. It has an external effect (deploy, publish, send a message, call a paid or production API).
4. The plan is broken badly enough that every path forward is a guess.
5. Debugging has stalled: repeated fixes failed, or the reproduction needs data or an environment you cannot see
   (see section 6 of [debugging-method.md](debugging-method.md)).

Anything else is a ruling. Checking in for reassurance spends the user's attention without adding information.

## Delegated work

- Give each worker the done condition and the proof you expect back (command, exit code, counts), not just the task.
- Treat the returned report as a claim. Read the diff it produced, confirm it touches only what it should, and re-run
  its check yourself before reporting it as done.
- Do not pass your own conclusion to an independent reviewer; give it the diff and the criteria, so it is not
  reviewing your reasoning instead of the change.

## Multi-session hand-off

When work will outlive the session, the next session (or the next agent) starts without your context, so the state
has to live somewhere the user controls. If the user wants a hand-off file, propose the structure below. It is a
project file the user chooses to keep, not agent memory, and you write or change it only when the user agrees.

- **Progress file**: what was done, what is in progress, the next task, the exact verification commands and their
  last outcome, open questions and pending approvals. Offer to update it when a session ends; write it only if the
  user agrees.
- **Criteria list**: every acceptance criterion with a status. Between sessions, only the status field changes;
  criteria are not rewritten or removed to make the list look finished. Mark one passing only after its proof ran.
- **Start-of-session checklist** the user can choose to adopt: confirm the working directory, read the progress file
  and recent history, check the working tree status, run the basic end-to-end check to catch breakage left behind,
  then pick the single highest-priority unfinished criterion.
- **One criterion at a time.** Finish and prove it before starting the next; commit only if the user asked for
  commits in this session.

A long-running-agent harness write-up from a coding-agent vendor describes this pattern (progress file plus history,
a criteria list where only the status changes, a start-of-session end-to-end check, one item at a time) and names the
failure modes it guards against: declaring the whole project done after part of it works, and marking items as
passing without an end-to-end test. Source:
https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents (published 2025-11-26).

A fresh session is safe at a completed-criterion boundary. Do not infer approvals from a previous session, even if a
progress file records them; confirm with the user.

## Not verified

- The five stop reasons are a policy choice, not a sourced finding.
- No controlled evidence was found that a progress file improves outcomes for agents in general; the source above is
  a vendor engineering write-up about its own harness, not a controlled study.
