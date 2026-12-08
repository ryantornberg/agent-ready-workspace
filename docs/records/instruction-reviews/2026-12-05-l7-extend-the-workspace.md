---
kind: record
last-reviewed: 2026-12-05
covers: docs/extend-the-workspace.md
reviewed-at: 88b1725, with the uncommitted change of the M4 slice L7 author
---

# Instruction review: docs/extend-the-workspace.md

This records the instruction review of M4 slice L7's change to the page on extending the workspace, for its author and whoever works down it.

**In short:** 2 findings, none blocking: 1 step, 1 enforcement.

## Scope

In scope: the uncommitted diff against cec5308 to this page, which adds to step 5, "Route it", a link on the lifecycle map for each new playbook or how-to, held by the `lifecycle_map` check. The rest of the page was read for lines the change makes stale: the purpose and **In short** lines, step 5's other bullets, steps 6 to 8 and "Rules".

Code read at 88b1725: `parts/lifecycle_map.py`, `parts/lifecycle_map.cases.json`, `kit/kit.json`. Pages read beside it: `AGENTS.md`, `INDEX.md` and its "Add a page" chain, `docs/lifecycle-map.md`, `docs/playbooks/README.md`, `docs/parts.md` "The kit" and the `kit_drift` row, `docs/decisions/0007-the-kit.md` "Drift".

This session had no shell, so nothing was run. Each verified mark rests on reading the files named.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "Steps", step 5, the new lifecycle-map bullet | Not blocking. In an instance made from the kit, the bullet has no route an agent can finish. `kit/kit.json` classes `docs/` as synced and names no seeded row for `docs/lifecycle-map.md`, so the map is synced; decision 0007's "Drift" says `kit_drift` fails a hand edit to a synced file until a person runs `python3 ws.py drift --keep PATH`, after which upgrades leave that file alone. An agent in an instance that adds a playbook therefore meets two checks that cannot both pass. Without the link, `lifecycle_map` fails. With it, `kit_drift` fails. The step names neither the keep nor who decides on it. Step 6 then ends the work uncommitted with a report, so nothing is harmed, but the page gives no default. The catalog and how-to index rows the same step asks for are synced too, though no check forces an edit to them; the new check is what makes the edit unavoidable. Verified, read: `kit/kit.json`, decision 0007 "Drift", the `kit_drift` row in `docs/parts.md`. That an instance's commit is refused this way is inferred; no instance was run. | fixed: the bullet now says that in an instance the map is synced, so the author keeps the instance's own copy with `python3 ws.py drift --keep docs/lifecycle-map.md` first, as decision 0007 says, and names the keep in the report. |
| 2 | enforcement | "Rules" | Not blocking. The new bullet is a must: a playbook or how-to lands with its link on the lifecycle map, in the same commit. Step 4 asks for a rules-table row for every must and never on a page, and the page's own rules hold it to that, but "Rules" has no row for it. The nearest, "A page's catalog or index row, and its route in, land in the same commit as the page", names neither the map nor the check. A row tagged `lifecycle_map#a playbook with no row on the map fails` and `lifecycle_map#a how-to with no row on the map fails` would state it. Verified, read: both cases exist in `parts/lifecycle_map.cases.json`. | fixed: "Rules" has a row for the map link, tagged with both `lifecycle_map` cases. |

## Checked with no finding

- contradiction: the bullet's scope, every playbook or how-to, lane pages included, matches the check, which judges a page with a `lane` key too, unlike the wrapper bullet above it. Its claim "The `lifecycle_map` check fails a playbook or how-to with none" matches `run`. Verified, read.
- trigger: the purpose and **In short** lines are unchanged and still route a new page here. The **In short** line lists a catalog row, a route in and a wrapper, and no more than before; it does not name the README's proof row either, so the summary is no less complete than it was. Verified, read.
- placement: the bullet sits in step 5 with the other routing rows a new page needs, and links the map rather than restating its rows. A note outside this page: INDEX.md's "Add a page" chain names `docs/layout.md`, `INDEX.md` and `README.md`, not `docs/lifecycle-map.md`, so the chain reminder does not show the map when a page is added. INDEX.md is a file the eval covers, and slice Z of M4's plan queues its edits. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M5`. Verified, read.
