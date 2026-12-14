# Sources for evidence-for-done

Last verified: 2026-12-10

Read when: you need to cite why a rule exists, or to re-check a dated fact before relying on it. Facts below are
scoped to the named source and date; tool behavior can change between versions.

## Research

- Wang, Pradel, Liu, "Are 'Solved Issues' in SWE-bench Really Solved Correctly? An Empirical Study"
  (arXiv 2503.15223, v2 revised 2025-09-09): 29.6% of plausible (test-passing) patches behave differently from the
  ground-truth patches, and manual inspection found 28.6% of those divergent patches certainly incorrect; weaknesses
  in patch validation inflate reported resolve rates by 6.2 absolute points. Basis for "passing tests is necessary,
  not sufficient". https://arxiv.org/abs/2503.15223
- Huang et al., "Large Language Models Cannot Self-Correct Reasoning Yet" (ICLR 2024): on reasoning tasks, without
  external feedback, self-correction does not reliably help. Basis for running checks rather than re-reading code,
  and for treating a worker's report as a claim. The paper does not study coding agents.
  https://arxiv.org/abs/2310.01798
- Kang et al., "Explainable Automated Debugging via LLM-driven Scientific Debugging" (AutoSD): hypothesis,
  experiment, observe loop for repair. Basis for the one-hypothesis-at-a-time method.
  https://arxiv.org/abs/2304.02195
- Xia et al., "Agentless": staged localization (file, function, line) before repair, then validation. Basis for
  localizing in stages. https://arxiv.org/abs/2407.01489

## Vendor docs and engineering posts (authoritative about the product, weak as outcome evidence)

- Engineering post (anthropic.com), "Effective harnesses for long-running agents" (published 2025-11-26): progress
  file plus git history as the hand-off; a structured feature list where agents only change the pass/fail field and
  may not remove or edit tests; a start-of-session routine that runs a basic end-to-end check; one feature at a time;
  failure modes include declaring victory early and marking features done without testing.
  https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
- Vendor docs (Claude Code site), "Best practices": ask for evidence (the command run and its output, or the
  screenshot) rather than "all tests pass"; a reviewer asked to find problems will always find something, so scope
  reviews; emphatic all-caps rules and "keep going" lines tend to cause over-application and over-work, while a
  check to pass is still worth giving; rules that cannot bend belong in automated event handlers or deny rules.
  https://code.claude.com/docs/en/best-practices
- Vendor docs (Claude Code site), goal feature: a session-scoped, prompt-based end-of-turn check; after each turn a
  small fast model judges the condition from what the conversation shows (it does not run commands or read files
  itself), and the goal clears when met or judged impossible. Conditions work best with one measurable end state, a
  stated check, and constraints such as "no other test file is modified". https://code.claude.com/docs/en/goal
- Vendor docs (Claude Code site), automation guide: an end-of-turn event handler that exits with code 2 (the
  blocking code) stops the turn from ending and returns its error output to the agent. After eight blocks in a row
  with no tool call between them, the next block is overridden; an environment setting raises that cap. The guide
  advises the handler to read the input field saying it already continued this turn and exit early when it is set,
  so it does not re-block a continuation it caused.
  https://code.claude.com/docs/en/hooks-guide
- Vendor docs (Claude Code site), skills: the bundled verify skill builds and runs the app to check a change by
  running it rather than relying on tests or type checks; the bundled run skill launches and drives the app. When the
  verify skill has no recorded launch recipe, it may record what worked as a project-level verify skill (at the repo
  root, or in the touched package of a monorepo), and at the repo root that project skill replaces the bundled one.
  https://code.claude.com/docs/en/skills

## Derivation note

A few general debugging habits in references/debugging-method.md (localize by layer, reduce the case, stop after
repeated failed fixes) are common practice that also appears in the MIT-licensed superpowers debugging skill
(https://github.com/obra/superpowers). The text here was written independently and is not copied; the parts with a
research basis cite AutoSD and Agentless above.

## Not verified

- No controlled study was found showing that strict test-first (write the failing test before any code) beats
  reproduce, fix, then prove for agents on repository-level tasks. The skill therefore does not require test-first.
- No source was found ranking executable feedback as the single strongest lever for coding agents; the skill makes
  only the narrower claim that it gives an external signal.
- Whether the bundled verify and run skills are user-invoked only (model invocation disabled). The skills page read
  on 2026-12-10 does not state it, and the changelog entry said to have stopped automatic verify runs (2.1.215) was
  not re-read on that date. The skill phrases the verify skill as a suggestion to the user either way.
- The exact text of the section on over-verification in current-model prompting guidance was not read; the
  proportionality rule rests on the best-practices page above.
- Numbers for Self-Debug, Reflexion and AutoCodeRover were not re-checked and are not cited.
- No evaluation of this skill has been run; its effect on outcomes is not measured.
