---
kind: record
last-reviewed: 2026-12-07
covers: docs/size-the-work.md
reviewed-at: 1dcf352, with the uncommitted change of the m4/h author
---

# Instruction review: docs/size-the-work.md

This records the instruction review of M4 slice H0b's change to the sizing page, for its author and whoever works down it.

**In short:** 1 finding, not blocking: 1 contradiction.

## Scope

In scope: the diff against cec5308 to this page. In three places, the ladder's Red team rung, step 2 of the feature ladder and the Slice row of the four phases, it says a plan's triage is in each linked record or in the plan's red team table. The whole page was read.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/red-team-review.md`, `docs/templates/hand-off-plan.md`, and the opening, "When it runs, and which page wins" and "What exists today and what is planned" of `docs/playbooks/review-orchestrator.md`. Nothing was run: the session has no shell.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "The feature ladder", step 5 | Not blocking. The step says of the review orchestrator "Its machinery is planned for M4, so until then you follow its steps by hand". The orchestrator's own page says the machinery exists: `python3 ws.py review round` dispatches the dimensions, `review collect` writes the table, and `review mark` writes the mark a pull request that changes code under `src/` needs before it opens. An agent that reviews by hand gets no mark, so `review_gate` refuses its pull request. It is not blocking because the step also sends the agent to that page, which names the commands. The text predates this change; delete the sentence. Verified, read. | fixed: the sentence is gone. |

## Checked with no finding

- step: step 2 names both places and defers to the red team page, which gives the default. Verified, read.
- trigger: the purpose line, the **In short** line and the gate are unchanged. Verified, read.
- enforcement: the change adds no must or never, and the rule that a plan nobody has red-teamed does not get built is unchanged. Verified, read.
- placement: each of the three places names where the triage is and leaves the rule to the red team page. Verified, read.
- eval-case: the page and its two marked sections are unproven with `prove-by` M9. Verified, read.
