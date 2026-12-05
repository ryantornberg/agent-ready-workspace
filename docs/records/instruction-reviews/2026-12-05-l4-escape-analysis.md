---
kind: record
last-reviewed: 2026-12-05
covers: docs/playbooks/escape-analysis.md
reviewed-at: 0dd9722, with the uncommitted change of the M4 slice L4 author
---

# Instruction review: docs/playbooks/escape-analysis.md

This records the instruction review of M4 slice L4's change to defect escape analysis, for its author and whoever works down its findings.

**In short:** 1 finding, none blocking: 1 step.

## Scope

In scope: the uncommitted diff against cec5308 to this page. That is the section "Where a code review is on record", its new opening paragraph and its new first table row, and step 2's search, which now reads `docs/records/reviews/findings` beside the plans. The rest of the page was read for lines the change makes stale, the six classes and their owners among them.

Read in the working folder: the findings records `docs/records/reviews/findings/m4-loop-fix/8d7c5109d9f9.md` and `d48153275470.md`, the completion record `docs/records/reviews/completions/m4-loop-fix/d48153275470.json`, the folders under `docs/records/reviews/`, and the diff in `.dispatch/change.diff`. Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/review-orchestrator.md` ("Collecting", "The mark", "The finding lifecycle"), `docs/templates/defect-register.md`.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "Where a code review is on record", the row for the review's records; step 2 | Not blocking. The row says a delta round covers the range in its `Range:` line "and the round's whole-branch pass covers the merge base to the tip". Step 2 tests each review with BASE, "the commit the review read from". On a delta round the findings record's only `Range:` line holds the delta: the `Range:` line of `d48153275470.md` runs from 8d7c510 to d481532, while its whole-branch pass read from `487daa5`, which appears only in the completion record's `base` field. The page names no place to read that base. Once the branch has merged, `git merge-base` with main returns the tip, not the old base. So an agent cannot test the whole-branch pass as written, and may leave it out of the covering reviews, though step 4 counts each covering review that did not raise the defect as a miss. The pass is the code dimension only, which matters when step 4 classes the miss. Verified, read: both findings records and the completion record. Inferred: what `git merge-base` returns after the merge. | fixed: the row and step 2 say a round in the review's records holds two reviews to test, its Range line's and its whole-branch pass, read from the completion record's base field. |

## Checked with no finding

- contradiction: the new paragraph says a review run through `review round` is on record in the review's own records, committed on its branch. That matches the review orchestrator's "Collecting" and "The mark", which keep the round to your own branch. A review of someone else's pull request, which commits nothing, stays in the pull request and plan rows. Verified, read.
- trigger: the purpose line, the **In short** line and "When it runs" are unchanged and still route a reviewed defect here. Verified, read.
- enforcement: the change adds no must or never; the rules table is unchanged. Verified, read.
- placement: the page links the review orchestrator's mark and records rather than restating how they are written. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M6`. Verified, read.
