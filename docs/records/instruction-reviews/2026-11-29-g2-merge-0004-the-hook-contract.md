---
kind: record
last-reviewed: 2026-11-29
covers: docs/decisions/0004-the-hook-contract.md
reviewed-at: 27ce466, rebuilt as the merge of main at 6e3e4f2 into f8ea3f4
---

# Instruction review: docs/decisions/0004-the-hook-contract.md, the G2 merge join

This records the review of the pages the merge of main into M4 slice G2 joined, for that merge's author. The merge's pre-merge parent is f8ea3f4, slice G2's fix round 4.

**In short:** no findings.

One review read the two guidance pages the merge joins, and its verdict is split into two records, one per page, each holding the same text. This one covers `docs/decisions/0004-the-hook-contract.md`; the other is `2026-11-29-g2-merge-readme.md`.

The branch was rebuilt after the review. The reviewed merge was 27ce466, of main at c81d8d6 into f8ea3f4. The merge this record comes with joins main at 6e3e4f2 into the same parent f8ea3f4. Main's only change between c81d8d6 and 6e3e4f2 is to M4's plan, so both pages are byte-identical in the two merges (verified, `git diff --quiet 27ce466` of each page).

## Scope

In scope: how the two sides' changes sit together in the merge, and whether either side's text was lost or invented. Each side's text was reviewed on its own branch and is not reviewed again here. Pages: `README.md` and `docs/decisions/0004-the-hook-contract.md`, the two guidance pages the merge's combined diff changes. The third file it changes, `docs/records/instruction-reviews/README.md`, is a record; its one conflict keeps G2's four rows, then L0's and L1's rows, each once.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- lost or invented text: the round-5 re-check's join verdict, read at 27ce466: a three-way line check over all 83 files found no line lost and none invented; `README.md` and decision 0004 are complete (verified by that reviewer). Repeated for this merge by its author: `git merge-file -p` of each page's three versions (f8ea3f4, the merge base de2afd0 and main at 6e3e4f2) exits 0, with no conflict, and its output is byte for byte the merged page (verified).
- contradiction, step, trigger, enforcement, placement, eval-case: the join resolved neither page by hand, so it adds no sentence, command, heading or tag that either side's own review did not read (inferred, from the clean three-way merge).
