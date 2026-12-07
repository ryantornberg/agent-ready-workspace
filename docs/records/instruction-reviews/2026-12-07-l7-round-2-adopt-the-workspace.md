---
kind: record
last-reviewed: 2026-12-07
covers: docs/adopt-the-workspace.md
reviewed-at: 5398e88, with the uncommitted change of the M4 slice L7 author
---

# Instruction review: docs/adopt-the-workspace.md

This records the instruction review of M4 slice L7's second fix round to adopt the workspace, for its author and whoever works down it.

**In short:** 1 finding, not blocking: 1 contradiction.

## Scope

In scope: the uncommitted diff against 5398e88 to this page, as `.dispatch/change.diff` holds it. It changes one sentence in the Note cell of the lifecycle map's row under "What transfers". The sentence now covers a kit upgrade that brings, removes or renames a procedure, and says to add, drop or repoint its link. The rest of the page was read for lines the change makes stale.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/decisions/0007-the-kit.md` as the author left it, `docs/extend-the-workspace.md`'s lines on the map, `docs/lifecycle-map.md`, `wslib/kit.py`, `parts/lifecycle_map.py`, `parts/links.py`, `parts/review_trailer.py`, and the earlier record `docs/records/instruction-reviews/2026-12-05-l7-fixes-adopt-the-workspace.md`.

This session had no shell, so it ran nothing. Each verified mark rests on reading the files named.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "What transfers", the lifecycle map's row, the first sentence of its Note cell | Not blocking. The cell still says "Give each procedure of your own a row there", while the changed sentence after it speaks of a procedure's "link". The map has one row per stage or topic, and a procedure is a link inside one. Extend the workspace says so: "a link in the row of its stage or topic". An agent that follows the first sentence adds a new row for one page. `lifecycle_map` passes that, since it accepts a link in any table row, so nothing corrects it. Verified, read: `docs/lifecycle-map.md` "By stage" and "Across every stage"; `docs/extend-the-workspace.md`; `run` in `parts/lifecycle_map.py`. Say "Link each procedure of your own in the row of its stage or topic". | fixed: the cell says to link each procedure in the row of its stage or topic. |

## Checked with no finding

- step: the changed sentence names the trigger, the three actions in the same order as the three cases, the commit they land in, and the review record that commit names. `review_trailer` judges a page a named record covers by that record, so the commit can pass. The tombstone case, which no check catches, is in decision 0007, which the sentence names. Verified, read: `parts/review_trailer.py`.
- trigger: the purpose sentence, the **In short** line and INDEX.md's row are unchanged and still fit. An upgrader who does not open this page gets the same reminder from the upgrade's report. Verified, read: `upgrade` in `wslib/kit.py`.
- enforcement: the changed sentence claims no check of its own, and the row's `lifecycle_map` check exists. The change adds no rule to the "Rules" table. Verified, read.
- placement: the row keeps the action to one sentence and leaves the reasons to decision 0007. Verified, read.
- eval-case: the page is marked `proof: unproven` with `prove-by: M5`. Verified, read: its front matter.
