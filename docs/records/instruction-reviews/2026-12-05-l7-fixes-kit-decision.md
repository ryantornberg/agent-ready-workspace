---
kind: record
last-reviewed: 2026-12-05
covers: docs/decisions/0007-the-kit.md
reviewed-at: c15dcce, with the uncommitted change of the M4 slice L7 author
---

# Instruction review: docs/decisions/0007-the-kit.md

This records the instruction review of M4 slice L7's fix round to decision 0007, the kit, for its author and whoever works down it.

**In short:** 3 findings, 2 blocking: 3 contradiction.

## Scope

In scope: the uncommitted diff against c15dcce to this page, as `.dispatch/change.diff` holds it. It adds the lifecycle map to the Seeded row of the "Three classes" table and adds a dated "Amended 2026-12-05, M4 slice L7" paragraph saying why. The rest of the record was read for lines the change makes stale: "Decision" in full, "What it gave up" and "Rules".

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/extend-the-workspace.md` and `docs/adopt-the-workspace.md` as the author left them, `docs/lifecycle-map.md`, `docs/templates/decision-record.md` "How a record changes", `kit/kit.json`, `parts/review_trailer.py` (`_as_the_kit_wrote_it`), `parts/lifecycle_map.py`, and the case names in `parts/kit_drift.cases.json`.

This session had no shell, so it ran nothing. Each verified mark rests on reading the files named. The working folder held commit c15dcce with the guidance pages copied in, and nothing else uncommitted. Where a finding rests on code, such as `kit/kit.json`, it is judged against c15dcce, as the playbook's step 2 says. A change to that code that the author has not committed would answer it.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "Decision", "Three classes": the Seeded row and the "Amended 2026-12-05" paragraph | Blocking. The record now says the lifecycle map is seeded. The same section says `kit/kit.json` holds the rules and that the first rule matching a file gives its class. At c15dcce, `kit/kit.json` has no rule for `docs/lifecycle-map.md`. The first rule that matches it is `{"path": "docs/", "class": "synced"}`, so the kit ships the map as synced. An instance that trusts this record and edits its map without `python3 ws.py drift --keep` fails `kit_drift`, which is what the amendment says seeding avoids. Verified, read: `kit/kit.json` "classes", where the only seeded `docs/` entries are the question log, the records' map, registers and review index, `docs/rules/`, the glossary and the feature layer walk. That the edit fails `kit_drift` is inferred from "Drift" and the case `kit_drift#a hand-edited synced file fails`; nothing was run. Commit the `kit/kit.json` rule with this amendment, or before it. | fixed: the commit adds the `kit/kit.json` rule `{"path": "docs/lifecycle-map.md", "class": "seeded"}`, which the reviewed folder lacked because the session read the commit before this one with the pages alone; `python3 ws.py check` passes with it (verified). |
| 2 | contradiction | The "Amended 2026-12-05" paragraph, against "Committing the kit's text" | Blocking. The amendment says an upgrade that brings a new procedure "leaves the instance to add its row, and the check names it". "Committing the kit's text" says an upgrade's commit carries `Instructions-review: skipped: as the kit wrote it`. It names one exception, a review record covering the README's corrected row. `review_trailer` judges each guidance page the commit changes against the hash the lock holds for it and fails one that differs, unless a named record covers it. The `lifecycle_map` check runs at the commit and fails the procedure the upgrade adds until the map links it. So the upgrade's commit must also edit the seeded map, and that edit then fails the kit's reason. The commit needs a second review record, one covering the map, which this record does not name. An instance that follows the record is refused at the upgrade's commit. Verified, read: `parts/review_trailer.py` `_as_the_kit_wrote_it`, which fails a changed page whose digest is not the lock's; `parts/lifecycle_map.py`. That the row must land in the upgrade's own commit, and that the commit is refused, is inferred; nothing was run. Name the map beside the README in "Committing the kit's text", or say the row lands in a later commit and how that commit passes. | fixed: the amendment says the upgrade's commit adds the row and names a review record that covers the map, as for the README's table, and that `review_trailer` judges the map by that record and the rest by the lock. |
| 3 | contradiction | "Decision", "Three classes": the Seeded row | Not blocking. The record is `status: accepted`. The decision record template says an accepted record "changes only by an amendment": a paragraph that starts `Amended YYYY-MM-DD, <who or which slice>:`, a new paragraph after a bold heading, or a list item marked `amended YYYY-MM-DD by <who>`. The change also rewrites the Seeded row in place, adding "the lifecycle map, to which each instance adds its own procedures" with no mark. A reader of the table can no longer see what was decided on 2026-11-23, and the row's edit is an exception to the template's rule that is not labelled as one. Verified, read: `docs/templates/decision-record.md` "Accepted" and its rules row "An accepted record changes only by an amendment", tagged `prose`. Leave the row as it was and let the amendment carry the change, or mark the row's addition as amended. | fixed: the Seeded row is back as it was decided, and the amendment says the map joins it. |

## Checked with no finding

- step: the amendment names its date and slice in the template's form, and its date, 2026-12-05, falls after the record's own date, as the `decisions` check requires. Verified, read: the front matter's `date: 2026-11-23`; `docs/templates/decision-record.md` "What the check holds".
- trigger: the **In short** line sums up the three classes without listing their files, so adding the map to one class leaves it true. INDEX.md's row for the kit is unchanged and still fits. Verified, read.
- enforcement: the change adds no rule to the "Rules" table. The existing row `kit_drift#an edited seeded file, and a file the kit never shipped, pass` is the case that would hold the seeded map once `kit/kit.json` classes it so. Verified, read: `parts/kit_drift.cases.json`.
- placement: the reason for the class change sits in this record as a dated amendment, and the how-tos that act on it, extend and adopt the workspace, link here rather than restate it. Verified, read.
- eval-case: a decision record states why the machinery works as it does and asks no step of an agent; the steps the change implies sit on extend the workspace and adopt the workspace, both marked unproven with `prove-by: M5`. Verified, read: their front matter.
