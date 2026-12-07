---
kind: record
last-reviewed: 2026-12-05
covers: docs/adopt-the-workspace.md
reviewed-at: c15dcce, with the uncommitted change of the M4 slice L7 author
---

# Instruction review: docs/adopt-the-workspace.md

This records the instruction review of M4 slice L7's fix round to adopt the workspace, for its author and whoever works down it.

**In short:** 3 findings, 2 blocking: 2 contradiction, 1 step.

## Scope

In scope: the uncommitted diff against c15dcce to this page, as `.dispatch/change.diff` holds it. It adds two sentences to the Note cell of the "What transfers" row for page kinds, layout, templates, playbooks and how-tos. They say the lifecycle map is seeded, and that the instance gives a row there to each procedure of its own and each one a kit upgrade brings. The rest of the page was read for lines the change makes stale: "The kit", both transfer tables, "Steps" and "Rules".

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/decisions/0007-the-kit.md` and `docs/extend-the-workspace.md` as the author left them, `docs/lifecycle-map.md`, `kit/kit.json`, `parts/review_trailer.py` (`_as_the_kit_wrote_it`), `parts/lifecycle_map.py`, and the case names in `parts/kit_drift.cases.json`.

This session had no shell, so it ran nothing. Each verified mark rests on reading the files named. The working folder held commit c15dcce with the guidance pages copied in, and nothing else uncommitted. Where a finding rests on code, such as `kit/kit.json`, it is judged against c15dcce, as the playbook's step 2 says. A change to that code that the author has not committed would answer it.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "What transfers", the row for page kinds, layout, templates, playbooks and how-tos, its Note cell | Blocking. The cell now says "The lifecycle map is seeded too" and tells the instance to give each procedure of its own a row there. At c15dcce, `kit/kit.json` has no rule for `docs/lifecycle-map.md`, and the first rule that matches it, `{"path": "docs/", "class": "synced"}`, makes it synced. A team that follows the cell edits a synced file without `python3 ws.py drift --keep`, and `kit_drift` fails the commit. That happens at step 6 or at the "When an adoption is done" item that runs `python3 ws.py drift`. Verified, read: `kit/kit.json` "classes". That the commit fails is inferred from decision 0007's "Drift" paragraph and the case `kit_drift#a hand-edited synced file fails`; nothing was run. Commit the `kit/kit.json` rule that classes the map seeded with this page, or before it. | fixed: the commit adds the `kit/kit.json` rule `{"path": "docs/lifecycle-map.md", "class": "seeded"}`, which the reviewed folder lacked because the session read the commit before this one with the pages alone; `python3 ws.py check` passes with it (verified). |
| 2 | step | The same Note cell, "and each one a kit upgrade brings" | Blocking. The cell asks for a row for each procedure an upgrade brings. It does not say that the row must land in the upgrade's own commit, or how that commit then passes. The `lifecycle_map` check runs at the commit and fails a procedure the upgrade adds with no row. The upgrade's commit carries `Instructions-review: skipped: as the kit wrote it`, as decision 0007's "Committing the kit's text" says. `review_trailer` fails that reason for any guidance page the commit changes whose hash is not the lock's, so a row added to the seeded map in that commit is refused unless a review record the commit names covers the map. Decision 0007 names such a record only for the README. An agent that follows this cell has no step for the review the map then needs, and its upgrade commit is refused. Verified, read: `parts/review_trailer.py` `_as_the_kit_wrote_it`; `parts/lifecycle_map.py`. That the commit is refused is inferred; nothing was run. Say in the cell, or in decision 0007 with a link from here, that the upgrade's commit also names a review record for the map. | fixed: the lifecycle map has its own row, which says an upgrade that brings a procedure adds its row in the upgrade's commit and names a review record that covers the map; decision 0007's amendment says so, and `review_trailer` judges a page a named record covers by that record (verified, read: the part's docstring). |
| 3 | contradiction | The same row, its Transfers cell against its Note cell | Not blocking. The Transfers cell says these pages transfer "synced, except the feature layer walk, which is seeded". The Note cell now names a second seeded page, the lifecycle map, so the row's two cells disagree on what the exceptions are. The map is also a reference page, not one of the row's page kinds, layout, templates, playbooks or how-tos. A reader who scans the Transfers column to learn what the instance owns misses the map. Verified, read: the row; `docs/lifecycle-map.md` front matter, `kind: reference`. Name the map in the Transfers cell, or move the sentence to a row of its own. | fixed: the map moved to a row of its own, "Yes, seeded", so the procedures row's exceptions are unchanged. |

## Checked with no finding

- trigger: the purpose sentence, the **In short** line and INDEX.md's row for this page are unchanged and still route a team adopting the workspace here. Verified, read.
- enforcement: the new sentence ties itself to the `lifecycle_map` check, which exists and fails a playbook or how-to with no row on the map. The change adds no must or never to the "Rules" table. Verified, read: `parts/lifecycle_map.py` and its cases.
- placement: the instruction sits in the row a team reads when it asks what the kit gives it, and links the lifecycle map rather than restating its rules. The class reasoning stays in decision 0007. Verified, read.
- eval-case: the page is marked `proof: unproven` with `prove-by: M5`. Verified, read: its front matter.
