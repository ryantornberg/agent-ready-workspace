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

## Re-check

A fresh session at the driver tier re-checked the page on 2026-12-05. It worked in a folder at faac11a that holds the pages as the author left them, with the change, `git diff cec5308` with the pages, in `.dispatch/change.diff`. Read: the page; `wslib/review.py` (`plan_round`, `run_round`, and the call that passes `--earlier`); the review orchestrator's steps 2, 9 and 10, "A review scales to its diff", "The round", "The finding lifecycle" and the paragraph after the steps. The session had no shell, so nothing was run.

| # | Verdict | Evidence |
|---|---|---|
| 1 | Settled. | Step 7 now says the round reads its own range, as the orchestrator's step 2 picks it, not the range the step names. It gives the round `--delta-from` the commit the last complete review covered, or the round reads the whole branch. That matches `plan_round`, which reads the delta from `delta_from` and the whole range from the merge base without it. Verified, read. One sentence that finding 1's evidence covered is unchanged; see what the first reading missed. |
| 2 | Settled. | Step 7 now says to write each settled item's outcome in the findings record's Disposition cell, in the lifecycle's forms. A fix names its check, a decline names where the defect lives, and an item that changes nothing, such as "already fixed" or "answer only", is declined with the code that shows why. It also says to give the round `--fixed` for the rows a fix settled. Verified, read. The fix left a wording gap; see what a fix broke. |
| 3 | Settled. | Step 7 now says: "When a round widens, as that page's direction rule says, put the stop to the author before you queue its findings." Verified, read. |

What a fix broke:

- Not blocking, step. Finding 1's fix names two of the round's flags, `--delta-from` and `--fixed`. A delta round starts each dimension that had a finding in an earlier round only when `--earlier` names it: `plan_round` adds those dimensions from its `earlier` argument alone, which `wslib/review.py` fills from `--earlier`. With only the two flags step 7 names, the delta round runs code over the delta, security when the delta changes a gate, the re-check and the whole-branch pass. It skips the dimension whose finding the walk-through just fixed, such as architecture. Name `--earlier` beside the two flags, or point to "The round" for every flag a delta round needs. Verified, read: `plan_round` and its caller. Inferred: which flags an agent passes.
- Not blocking, step. Finding 2's fix says to write "each settled item's outcome in that review's findings record". Most of the queue comes from step 2: line threads, comments and the overview's findings. Those items have no row in a findings record; only the items step 7's own round adds do. The step does not say which items have a row, so an agent may hunt for a row that does not exist. Say "each settled item that came from a round's findings table". Verified, read: steps 2 and 7. Inferred: the hunt.
- Not blocking, step. Finding 3's fix tells the agent to put the stop to the author, but gives no default when the author does not answer. Steps 4, 6 and 8 each give one. Verified, read.

What the first reading missed:

- Not blocking, contradiction. Step 7 still says: "Leave out commits that change only guidance pages: their instruction review ran in step 5, and the orchestrator does not review them." The round cannot leave commits out. It reads from the merge base, or from `--delta-from`, to the tip. In a range that mixes rows, the scale rule counts the guidance paths, so code, architecture, security and test adequacy read those commits too. The sentence holds only for the check "When there are none, go to step 8". The first reading cited the scale rule in finding 1's evidence but did not name this sentence. Verified, read: step 7 and "A review scales to its diff".

Author's dispositions after the re-check, 2026-12-05: fixed, step 7 points to the round's flags for a delta round and names `--earlier` beside `--delta-from` and `--fixed`; fixed, the outcome goes in the findings record only for an item that came from a round's findings table; fixed, the stop has a default, queue nothing more and go to step 8; fixed, the guidance-only sentence now sends a pass whose commits change only guidance pages to step 8, and no longer says the round leaves such commits out. No further re-check.
