---
kind: record
last-reviewed: 2026-12-05
covers: docs/playbooks/feedback-walkthrough.md
reviewed-at: 0dd9722, with the uncommitted change of the M4 slice L4 author
---

# Instruction review: docs/playbooks/feedback-walkthrough.md

This records the instruction review of M4 slice L4's change to the feedback walk-through, for its author and whoever works down its findings.

**In short:** 3 findings, none blocking: 2 contradiction, 1 step.

## Scope

In scope: the uncommitted diff against cec5308 to this page. That is step 7, which now sends each dimension at the tier its dimension names and runs the review with `python3 ws.py review round` and `review collect` on your own branch in this repository. The rest of the page was read for how step 7 fits it: the queue and outcomes of steps 3 to 6, the "Outcomes" table and the rules table.

Read in the working folder: `wslib/review.py` (`plan_round`, `run_round`), `wslib/collect.py` (`state`), and the diff in `.dispatch/change.diff`. Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/review-orchestrator.md` (steps 2 and 9, "The round", "Collecting", "The finding lifecycle", the paragraph after the steps), `docs/orchestration.md` ("Limits").

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "Steps", step 7 | Not blocking. Step 7's input is "the commits made since the last pass through this step, or since step 1's head commit", leaving out guidance-only commits, and it says to review "that range" with `review round`. The round does not review that range. A full round reads the merge base to the tip. A delta round starts only from a commit an earlier complete review covered (`--delta-from`), which step 1's head commit is not on the first pass. The scale rule takes every path in the range, guidance pages included, when it mixes rows. "Collecting" also refuses a `--base` that differs from the merge base where `origin/main` exists. So the first pass reviews the whole branch, including commits the pull request's reviewers already read, and its findings join the queue. Verified, read: step 7, and the review orchestrator's step 2, "A review scales to its diff", "The round" and "Collecting". Inferred: what the round does with step 1's head commit, not run. | fixed: step 7 says the round reads its own range, as the orchestrator's step 2 picks it, and to give it --delta-from the commit its last complete review covered. |
| 2 | step | "Steps", step 7, and "Outcomes" | Not blocking. Step 7 makes each finding of the round a queue item that steps 3 to 6 settle with an outcome: fix, decline, already fixed, answer only or skip. The page never says to write that outcome in the findings record's Disposition cell, in the forms [the finding lifecycle](../../playbooks/review-orchestrator.md#the-finding-lifecycle) requires: a fix that names its check, a decline that names where the defect lives, a deferral that quotes an open defect register row. It also never says to pass the next round `--fixed` for rows settled by a change, which step 9 of the orchestrator needs. "Already fixed" and "Answer only" map to no disposition there. Rows the walk-through settled stay `open` in the record, or, once marked fixed by hand, the collector counts the next round not complete without the re-check. Verified, read: step 7, "Outcomes", and the orchestrator's step 9 and "The finding lifecycle". Inferred: the collector's verdict, from `state` and the orchestrator's "Collecting", not run. | fixed: step 7 says to write each settled item's outcome in the findings record's Disposition cell in the lifecycle's forms, and to give the round --fixed the rows a fix settled. |
| 3 | contradiction | "Steps", step 7, its loop | Not blocking. Step 7 loops until a round finds nothing, or until a pass whose findings were all skipped or declined. The review orchestrator now ends rounds by its direction rule: an attended loop ends on a round that only finishes earlier work, and a round that widens stops the loop for the person. Under step 7, the walk-through queues a widening round's findings and goes on, which the orchestrator says stops it. The author is present, but the page does not say to put the stop to them. Verified, read: step 7, the orchestrator's paragraph after the steps and its direction rule, and "Limits" in `docs/orchestration.md`. | fixed: step 7 says a round that widens puts the stop to the author before its findings are queued. |

## Checked with no finding

- trigger: the purpose line, the **In short** line and "When to use it" are unchanged and still route an author's walk through the comments here, and someone else's pull request to the orchestrator. Verified, read.
- enforcement: the change adds no must or never; the rules table's row on reviewing the round's commits stays true with the new tier wording. Verified, read.
- placement: step 7 links [the round](../../playbooks/review-orchestrator.md#the-round) for how to run it instead of restating its options. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M6`. Verified, read.
