---
kind: record
last-reviewed: 2026-12-07
covers: docs/lifecycle-map.md
reviewed-at: d13246f, with the uncommitted change of the m4/l5 author
---

# Instruction review: docs/lifecycle-map.md

This records the instruction review of slice L5's change to the lifecycle map, for its author and whoever works down it.

**In short:** 2 findings, none blocking: 1 contradiction, 1 trigger.

## Scope

In scope: the diff against d13246f to this page, which adds teach-back, and M6, to the "Design and plan" row. The rest of the page was read for rows the new page belongs in and for rows M4's review loop makes stale.

Read beside it: `AGENTS.md`, `INDEX.md`, the teach-back playbook, the review orchestrator, the playbook catalog and slices L5 to L7 of M4's plan. Nothing was run: this session has no shell.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | trigger | "By stage", the "Pull request and merge" row | Not blocking. Teach-back runs at two points: before a plan is approved, and before a pull request is published where a person publishes. The map lists it under "Design and plan" only, so a reader at the pull request stage, in a team's workspace, does not find it. The map already lists a page in two stages where it serves both, as it does test first. Add it to this row, with M6 in the State cell. Verified, read: "When it runs" on the teach-back page, and the "Build" and "Test" rows here. | fixed: the row links the page, with M6 in its State |
| 2 | contradiction | "By stage", the "Review" row, its Planned cell | Not blocking, and older than this change. The cell still plans "A review mark, and a gate that needs one before a pull request opens, in M4". Both exist: the review orchestrator's "What exists today" table names `python3 ws.py review mark` and the `review_gate` hook. This page's own word "Planned" means something still to be built. Verified, read: that table, "The mark" on the same page, and the `review_gate` entry in `workspace.json`. | deferred to slice L7, whose branch already rewrites this cell and merges first |

## Checked with no finding

- step: the page holds no steps; the new link resolves to the new page. Verified, read.
- enforcement: the rule that a commit adding a playbook updates its row here is tagged `prose`, with its check named as planned for M4, which is still true: no `lifecycle_map` part is in `workspace.json`. Verified, read.
- placement: the row names the page and its milestone only, and leaves the proof state to the page's front matter. "Draft, M4, M6 and M9" covers the pages in the row. Verified, read.
- eval-case: a reference page that asks no new behavior of an agent. Verified, read.
