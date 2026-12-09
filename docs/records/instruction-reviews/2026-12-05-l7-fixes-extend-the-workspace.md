---
kind: record
last-reviewed: 2026-12-05
covers: docs/extend-the-workspace.md
reviewed-at: c15dcce, with the uncommitted change of the M4 slice L7 author
---

# Instruction review: docs/extend-the-workspace.md

This records the instruction review of M4 slice L7's fix round to extend the workspace, for its author and whoever works down it.

**In short:** 1 finding, 1 blocking: 1 contradiction.

## Scope

In scope: the uncommitted diff against c15dcce to this page, as `.dispatch/change.diff` holds it. It changes one bullet of step 5: in an instance made from the kit, the lifecycle map is now called seeded and the instance's own to edit, and the step to keep the instance's copy with `python3 ws.py drift --keep` first is gone. The rest of the page was read for lines the change makes stale: "What this page covers", steps 5 to 8 and "Rules".

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/decisions/0007-the-kit.md` and `docs/adopt-the-workspace.md` as the author left them, `docs/lifecycle-map.md`, `kit/kit.json`, `parts/lifecycle_map.py` and its cases, and the case names in `parts/kit_drift.cases.json`.

This session had no shell, so it ran nothing. Each verified mark rests on reading the files named. The working folder held commit c15dcce with the guidance pages copied in, and nothing else uncommitted. Where a finding rests on code, such as `kit/kit.json`, it is judged against c15dcce, as the playbook's step 2 says. A change to that code that the author has not committed would answer it.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "Steps", step 5, the bullet on the lifecycle map | Blocking. The bullet now says that in an instance made from the kit "the map is seeded, so it is the instance's own to edit". It also drops the step that kept the instance's copy first with `python3 ws.py drift --keep docs/lifecycle-map.md`. At c15dcce, `kit/kit.json`, which decision 0007 names as the one source of each file's class, has no rule for `docs/lifecycle-map.md`. The first rule that matches it is `{"path": "docs/", "class": "synced"}`, so in an instance the map is synced. An agent that follows the bullet in an instance edits the map without a keep. `kit_drift` then fails the commit, and step 7 ends in a report with the page uncommitted. Verified, read: `kit/kit.json` "classes"; decision 0007 "Three classes", which says the first matching rule gives the class. That the instance's commit fails is inferred from decision 0007's "Drift" paragraph and the case `kit_drift#a hand-edited synced file fails`; nothing was run. Commit a `kit/kit.json` rule that classes the map seeded before or with this page, or restore the keep step until that rule exists. | fixed: the commit adds the `kit/kit.json` rule `{"path": "docs/lifecycle-map.md", "class": "seeded"}`, which the reviewed folder lacked because the session read the commit before this one with the pages alone; `python3 ws.py check` passes with it (verified). |

## Checked with no finding

- step: the rest of step 5 still names an input and an output. The link to decision 0007 and the `lifecycle_map` check it names both exist, and the check fails a playbook or how-to with no row, as the bullet says. Verified, read: `parts/lifecycle_map.py`.
- trigger: the change leaves the purpose sentence, the **In short** line and INDEX.md's row for this page as they were. A request to add a page or fix one still routes here. Verified, read.
- enforcement: the rules row "A playbook or how-to lands with its link on the lifecycle map" names `lifecycle_map#a playbook with no row on the map fails` and `lifecycle_map#a how-to with no row on the map fails`, and both cases exist and show the rule. The change adds no must or never. Verified, read: `parts/lifecycle_map.cases.json`.
- placement: the instance's handling of the map stays one clause on this page, with decision 0007 linked for the reason, rather than restating the kit's classes. Verified, read.
- eval-case: the page is marked `proof: unproven` with `prove-by: M5`. Verified, read: its front matter.
