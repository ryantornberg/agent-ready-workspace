---
kind: record
last-reviewed: 2026-12-08
covers: docs/playbooks/README.md
reviewed-at: f4390e2
---

# Instruction review: docs/playbooks/README.md

This records the instruction review of the playbook catalog as M4 slice L5 joins main at db61276, for the slice's author.

**In short:** no findings.

## Scope

In scope: the diff against db61276 to this page, in `.dispatch/change.diff`. It adds teach-back's row to "The catalog", rewrites the sentences on waiting pages in the third of the "Three ways to follow a playbook", and changes the rules row on wrappers. The rest of the page was read for lines that disagree with these.

Read beside it: `AGENTS.md`, `INDEX.md`, the teach-back playbook, extend the workspace, the review orchestrator, git-host operations, the `waiting` entries of `workspace.json` in the diff, and M4's plan by search. Code read: the diffs of `parts/wrappers.py` and `parts/wrappers.cases.json`.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the manifest's entries for the review orchestrator and teach-back name M6, as the page says, and both pages carry `prove-by: M6`. The old sentence, that slice L5 was to move the review orchestrator's entry, is gone now that the slice has moved it. Verified, read.
- step: a reader with no wrapper for the four pages is sent to their rows, and each has one in "The catalog". Verified, read.
- trigger: teach-back's row names both moments the playbook names, limits the second to where a person publishes, and says the person runs it and an agent only asks. It does not take a request from the red team review's row, which is for a fresh critic's attack on a plan. Verified, read.
- enforcement: the case the rules row adds, "a waiting entry for a past milestone, for none, or for a lane page fails", exists and shows the limit the row now states. The row's other cases exist. Verified, read. Inferred: they pass; not run.
- placement: the row says when to use the playbook and restates none of its steps. Verified, read.
- eval-case: this is a reference page, and the behavior it routes to is on a playbook marked unproven with `prove-by: M6`. Verified, read.
