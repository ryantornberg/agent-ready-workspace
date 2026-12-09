---
kind: record
last-reviewed: 2026-12-05
covers: docs/playbooks/escape-analysis.md
reviewed-at: 604a593, with the uncommitted change of the M4 slice L4 author
---

# Instruction review: docs/playbooks/escape-analysis.md

This records the second instruction review of M4 slice L4's change to defect escape analysis, for its author and whoever works down its findings.

**In short:** 1 finding, none blocking: 1 contradiction.

## Scope

In scope: the diff against cec5308 to this page, in `.dispatch/change.diff`. That is "Where a code review is on record", with its new opening paragraph and its new first table row; step 2's search of `docs/records/reviews/findings` and its two reviews per delta round; step 3's rule that a carried row is one sighting; and the owner of "Deferred then lost" in "The six classes", which now sends a code review's deferred finding to the defect register template and any other finding to the page that named where it went. The first review, `2026-12-05-l4-escape-analysis.md`, settled the first three; this review read them again and gave most of its reading to the class table's row. The rest of the page was read for lines the change makes stale.

Read in the working folder: the findings records `docs/records/reviews/findings/m4-loop-fix/8d7c5109d9f9.md` and `d48153275470.md`, their `Range:` and `Carries:` lines and the Disposition cells of `d48153275470.md`; the folders under `docs/records/reviews/`, the mark `marks/m4-loop-fix/d48153275470.json` among them; and the diff. Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/review-orchestrator.md` ("Collecting", "The mark", "The finding lifecycle"), `docs/templates/defect-register.md`, `docs/code-review.md`, `docs/playbooks/instruction-review.md` ("The record").

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "The six classes", the row "Deferred then lost" | Not blocking. The row sends every code review's deferred finding to the defect register template, "since a deferral names an open register row". That holds only for a disposition the mark has judged since slice L4. The page's own table under "Where a code review is on record" lists code reviews on record in pull requests and in plans, which no check holds to the register, and findings records written before L4. The findings record `docs/records/reviews/findings/m4-loop-fix/d48153275470.md`, on main, defers nine rows "to the next machinery pull request, listed in the M4 plan's Results" or "to the next full EVIDENCE.md run", and none to a register row. A defect lost from one of those rows went missing in the plan's Results, yet step 4 gives the miss to the register template, and step 5's proposal goes to a page that never held it. Say that a code review's deferral names a register row where the mark judged it, and that any other deferral, such as an older one or one in a plan or a pull request, goes to the page that named where it went. Verified, read: the row, the table above it, and the Disposition cells of `d48153275470.md`. Inferred: where step 4 would place such a miss. | fixed: the row now sends a code review's deferral that quotes a register row, as the mark requires since slice L4, to the register template, and any other deferral, older ones and those in a plan, a pull request or an instruction review, to the page that named where it went. |

## Checked with no finding

- step: the new table row's command, `git grep -n "^Range:" -- docs/records/reviews/findings`, matches the records as written: both `m4-loop-fix` findings records hold a `Range:` line at the start of a line, and `d48153275470.md` names `8d7c5109d9f9.md` on its `Carries:` line, as step 3's rule on carried rows says. The folders the row names, `findings/`, `completions/` and `marks/`, each hold a record of `m4-loop-fix`. The anchor `../templates/defect-register.md#when-to-add-a-row` resolves to "When to add a row". Verified, read. Inferred: the grep's output; not run.
- trigger: the purpose line, the **In short** line, "When it runs" and the `INDEX.md` row, "Why a review missed a defect; defect escape analysis", are unchanged, and still route a reviewed defect here. Verified, read.
- enforcement: the change adds no must or never; the rules table is unchanged and its tags still hold. Verified, read.
- placement: the page links the review orchestrator's mark and the defect register template, and states only what this procedure reads from them. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M6`. Verified, read.
