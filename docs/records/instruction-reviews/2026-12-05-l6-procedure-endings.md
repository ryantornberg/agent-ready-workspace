---
kind: record
last-reviewed: 2026-12-05
covers: docs/procedure-endings.md
reviewed-at: 04c6800, with the uncommitted change of the M4 slice L6 author
---

# Instruction review: docs/procedure-endings.md

This records the instruction review of M4 slice L6's change to procedure endings, for its author and whoever settles its findings.

**In short:** 1 finding, 1 blocking: 1 step (blocking).

## Scope

In scope: the uncommitted diff against 04c6800 to this page, the "Who pushes" cell of the push table's row "Machinery, on its own branch". The rest of "The push" was read for the other rows' wording on a team's workspace.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/decisions/0023-the-merge-policy.md`, `docs/changing-the-machinery.md` (steps 5 and 6), `docs/playbooks/git-host-operations.md` (the "Create a pull request" row and the rules table). The reviewer had no shell and ran no test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "The push": the row "Machinery, on its own branch", column "Who pushes" | Blocking. The cell used to end "in a team's workspace, a person does", which covered pushing the branch as well as publishing and merging. It now ends "where the repository's merge policy is `person`, the default for a team's workspace, a person merges", so in the column that says who pushes, nothing says who pushes the branch in a team's workspace, and nothing says who publishes there. Changing the machinery's step 5 says "In this repository an agent may push; in a team's workspace, a person does", git-host operations' rules say "In a team's workspace, a person pushes; the agent gives the command", and the contract says a person publishes there. The cell's opening "As changing the machinery says" points to the rule, but an agent reading this table to finish a procedure is told only that a person merges, and may push the branch itself. Keeping "in a team's workspace, a person pushes the branch and publishes" beside the merge policy closes it. Verified, read: the cell, `docs/changing-the-machinery.md` step 5, `docs/playbooks/git-host-operations.md`'s rules, `AGENTS.md`. | fixed: the cell now says that in a team's workspace a person pushes the branch, publishes and merges, beside the merge policy |

## Checked with no finding

- contradiction: the cell's statements that hold, that this repository's agent publishes and merges once CI passes and that a person merges in a `person` repository, agree with decision 0023 and changing the machinery's step 6. Verified, read.
- trigger: the page's purpose line and **In short** are unchanged. Verified, read.
- enforcement: the cell adds no must or never of its own; who merges in a `person` repository is held by `review_gate` and `ws.py merge`, as decision 0023 says. Verified, read.
- placement: the cell links the merge policy instead of restating it, and leaves the commands to changing the machinery. Verified, read.
- eval-case: the change asks no new behavior of an agent; the page is a reference page with no proof mark and no eval case of its own. Verified, read.
