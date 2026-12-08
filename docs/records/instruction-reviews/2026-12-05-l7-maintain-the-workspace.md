---
kind: record
last-reviewed: 2026-12-05
covers: docs/maintain-the-workspace.md
reviewed-at: 88b1725, with the uncommitted change of the M4 slice L7 author
---

# Instruction review: docs/maintain-the-workspace.md

This records the instruction review of M4 slice L7's change to the page on maintaining the workspace, for its author and whoever works down it.

**In short:** 2 findings, none blocking: 1 enforcement, 1 placement.

## Scope

In scope: the uncommitted diff against cec5308 to this page. It adds to the "Duties an event sets off" row for a page moved, renamed or archived a change to the page's link on the lifecycle map, and says the `lifecycle_map` check fails a row that links an archived page. The rest of the page was read for lines the change makes stale: "What the checks catch for you", the other event rows, and "Rules".

Code read at 88b1725: `parts/lifecycle_map.py`, `parts/lifecycle_map.cases.json`. Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/lifecycle-map.md`, `docs/layout.md` "Archiving a page", `docs/decisions/0015-retired-pages-move-to-an-archive.md`, `docs/parts.md` "The parts here".

This session had no shell, so nothing was run. Each verified mark rests on reading the files named.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | enforcement | "Duties an event sets off", the row "A page is moved, renamed or archived" | Not blocking. The new clause puts "the `lifecycle_map` check fails a row that links an archived page" where the row's other clauses put the check that catches what is left undone ("the `links` check names each one left", "the `wrappers` check names each one left"). An agent reads it as the net for a forgotten map update, and for an archived how-to it is not. Layout's "Archiving a page" leaves a tombstone at a how-to's old path under `docs/`, so the map row that is not updated links the tombstone, which is neither archived nor a procedure, and both `lifecycle_map` and `links` pass. A moved or renamed page is caught by `links`, not this check, and an archived playbook by `links` too, since nothing is left at its old path. Say that the check passes a row that still links a tombstone, as `docs/parts.md`'s row does. Verified, read: `run` in `parts/lifecycle_map.py`; layout's "Archiving a page"; the `lifecycle_map` row in `docs/parts.md`. | fixed: the clause now says the check fails a row linking a path under `archive/`, not one that still links a tombstone, which is checked by hand. |
| 2 | placement | "What the checks catch for you" | Not blocking. The page keeps a table of drift a check finds on its own, so that it needs no duty, and the change gives the new check no row there. What `lifecycle_map` catches, a playbook or how-to missing from the map and a row that links an archived page, is stated only inside the archive duty row. A reader looking for what is caught for them misses it. A row such as "A playbook or how-to with no link on the lifecycle map, or a map row that links an archived page — `lifecycle_map` — At the commit and in CI" would put it with the other drift. Verified, read. | fixed: "What the checks catch for you" has a `lifecycle_map` row. |

## Checked with no finding

- contradiction: the new clause agrees with the map's own rule and with `docs/parts.md`'s row on what the check fails. Verified, read.
- step: the duty, change the page's link on the lifecycle map, is one an agent can do, since the map's rows link pages by path. Verified, read.
- trigger: the purpose and **In short** lines are unchanged, and INDEX.md still routes "Upkeep; maintenance duties" here. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M5`. Verified, read.
