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

## Re-check

A fresh session at the driver tier re-checked the page on 2026-12-05. It worked in a folder at faac11a that holds the pages as the author left them, with the change, `git diff cec5308` with the pages, in `.dispatch/change.diff`. Read: the page; `docs/records/reviews/findings/m4-loop-fix/d48153275470.md` (its `Range:` and `Carries:` lines); `docs/records/reviews/completions/m4-loop-fix/d48153275470.json` (its `base` and `range` fields); the names of the records under `docs/records/reviews/*/m4-loop-fix/`; and the review orchestrator's "A review scales to its diff" and "Collecting". The session had no shell, so nothing was run.

| # | Verdict | Evidence |
|---|---|---|
| 1 | Settled. | The row now says the whole-branch pass covers the range from the `base` field of the completion record beside the findings record to the tip, and step 2 tests both reviews. `d48153275470.json` holds `"base": "487daa53..."` and `"range": "8d7c5109...d4815327..."`. The findings record's `Range: 8d7c5109...` line starts its line, so the row's `git grep -n "^Range:"` finds it. Verified, read. Inferred: the grep's output; not run. |

What a fix broke:

- Not blocking, step. Step 2 now says "A round in the review's records holds two reviews to test". That holds for a delta round. On a full round, the whole-branch pass is the code dimension over the whole range, as the review orchestrator's "A review scales to its diff" says, so the two are one session over one range. `dispatches/m4-loop-fix/` holds a `whole-branch-1` record for the delta round at d481532 and none for the full round at 8d7c510. Step 4 counts each covering review that did not raise the defect as one miss, so a full round gives two misses for one session. Say that on a full round the two are one review. Verified, read: the dispatch records' names and the orchestrator's paragraph. Inferred: the double count.

What the first reading missed:

- Not blocking, step. Step 3 searches `docs/records` for sightings, and step 4 counts each sighting that did not lead to a fix as one miss. Each findings record carries every row of the record before it, as the orchestrator's "Collecting" says, and `d48153275470.md` names `8d7c5109d9f9.md` on its `Carries:` line. So a finding raised in a branch's first round appears in every later findings record of that branch, and the search returns it once per round. The page does not say that a carried row is one sighting, read in the newest record with its last disposition. Verified, read: the `Carries:` line and "Collecting". Inferred: the repeated count.

Author's dispositions after the re-check, 2026-12-05: fixed, step 2 now says that on a full round the `Range:` line's review and the whole-branch pass are one review over one range; fixed, step 3 now says a row carried through several records of one branch is one sighting, read in the newest record with its last disposition. No further re-check.
