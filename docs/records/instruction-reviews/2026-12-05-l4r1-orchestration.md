---
kind: record
last-reviewed: 2026-12-05
covers: docs/orchestration.md
reviewed-at: 604a593, with the uncommitted change of the M4 slice L4 author
---

# Instruction review: docs/orchestration.md

This records the instruction review of M4 slice L4's change to the orchestration page, for its author and whoever works down its findings.

**In short:** 1 finding, none blocking: 1 contradiction.

## Scope

In scope: the diff against cec5308 to this page, in `.dispatch/change.diff`. It adds one sentence to the "An attended review loop" bullet under "Limits": a code review's loop also stops for the person on a round that widens, as the direction rule says. The rest of the page was read for lines the change makes stale: the other bullet under "Limits", "Fresh context for critics" and the table under "What enforces this".

Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/review-orchestrator.md` (the paragraph after the steps, "The round", "The finding lifecycle" and its rules table), `docs/playbooks/feedback-walkthrough.md` (step 7), and the diff in `.dispatch/change.diff`.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; how a reader takes a sentence is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "Limits", both bullets | Not blocking. The new sentence puts the stop on a widening round inside the bullet for an attended review loop. The bullet for an unattended run still says only that it "stops after the fix rounds its plan allows, and after three when the plan sets no limit". The review orchestrator applies the direction rule to every loop: its rule row says a round that is neither fewer nor narrower "stops the loop for the person", with no word on attended or unattended, and the paragraph after its steps says "The rounds end by the direction rule, not a count", then "An unattended run also stops at the fix rounds the limits allow it". An agent running an unattended code review loop by this page goes on through a widening round until its round limit; by the orchestrator it stops and reports. Say on the unattended bullet, or once for both, that a code review's loop stops on a round that widens. Verified, read: both bullets, the orchestrator's direction rule row and the paragraph after its steps. Inferred: that the orchestrator's "also" carries the direction rule to an unattended run. | fixed: the stop on a widening round is now its own bullet, for a code review's loop attended or not. |

## Checked with no finding

- step: the sentence asks for a stop and names who it stops for, the person; the link `playbooks/review-orchestrator.md#the-finding-lifecycle` resolves to the heading "The finding lifecycle", which holds the direction rule and how its rows are counted. Verified, read.
- trigger: the purpose line, the **In short** line and the `INDEX.md` row, "Which model and effort a task gets; delegating; tiers", are unchanged, and the change does not widen what the page is for. Verified, read.
- enforcement: the new stop links its rule, and the direction rule's row on the review orchestrator is tagged `prose`. This page's "What enforces this" table holds no row for the attended loop, before the change or after it, and the cap exception beside it is also linked, not tagged here. Verified, read.
- placement: the page states the stop in one sentence and links the direction rule rather than restating how rows are counted. The page is not in the always-loaded layer. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M4`, and its "Delegating" section carries its own unproven mark. Verified, read.
