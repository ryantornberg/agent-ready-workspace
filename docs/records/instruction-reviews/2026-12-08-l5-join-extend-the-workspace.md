---
kind: record
last-reviewed: 2026-12-08
covers: docs/extend-the-workspace.md
reviewed-at: f4390e2
---

# Instruction review: docs/extend-the-workspace.md

This records the instruction review of extend the workspace as M4 slice L5 joins main at db61276, for the slice's author.

**In short:** no findings.

## Scope

In scope: the diff against db61276 to this page, in `.dispatch/change.diff`. It changes step 5's bullet on the wrapper: the wrapper is the default, for an unproven page too, and only an approved plan of the kit's puts one of the kit's own pages on the waiting list. The rest of the page was read for lines that disagree with it, with the lifecycle map bullet that main brought beside it.

Read beside it: `AGENTS.md`, `INDEX.md`, the playbook catalog, the lifecycle map, the diff of `kit/seed/evals-README.md`, the `waiting` entries of `workspace.json` in the diff, M4's plan by search, and the page's record `2026-12-07-l5-extend-the-workspace.md`. Code read: the diffs of `parts/wrappers.py` and `parts/wrappers.cases.json`.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the bullet, the catalog and the seed eval page agree that a page gets its wrapper unless the waiting list names it, and the seed page says, as this one does, that the list is for the kit's own pages. M4's plan says that teach-back and the review orchestrator wait for M6, so this slice's two entries meet the condition. Verified, read.
- step: the bullet names the file and the entry, says the change is machinery, and gives a default. Verified, read.
- trigger: "Only when an approved plan of the kit's says" keeps an author from leaving out the wrapper because a page is unproven, which both findings of the earlier record were about. Verified, read.
- enforcement: the rules row on the wrapper allows for the waiting list, and its three cases exist. The check cannot tell a kit's page from an instance's, and neither page says that it does. Verified, read. Inferred: the cases pass; not run.
- placement: which pages wait stays on the catalog, and this page holds what an author adds. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M5`. Verified, read.
