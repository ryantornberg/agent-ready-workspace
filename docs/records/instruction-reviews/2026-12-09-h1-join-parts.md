---
kind: record
last-reviewed: 2026-12-09
covers: docs/parts.md
reviewed-at: 4f0a87a, with the uncommitted change of the H1 join's author
---

# Instruction review: docs/parts.md

This records the instruction review of the parts page as the H1 join brings in slice L6's merge policy, for its author.

**In short:** no findings.

## Scope

In scope: the page's change since the base commit `4f0a87a`. That is the `before-edit` row for `"repositories"` and the `before-shell` row of the needs table under "A hook", and the `review_gate` and `outward_write` rows of the table under "The parts here". The rest of the page was read for statements the change makes false.

Read beside it: `AGENTS.md`, `INDEX.md`, the change in `.dispatch/change.diff`, `README.md` as changed, `docs/decisions/0004-the-hook-contract.md` as changed, `docs/changing-the-machinery.md` as changed, the L6 section of the M4 plan, `workspace.json`, and `wslib/merge.py` in part. The other pages the contract and the index link to were not opened.

The folder holds the branch's commit, not the join. Main's newer files are not in it: decision 0023, `wslib/policy.py`, and L6's `review_gate`, `outward_write` and their cases. Claims that rest on them are marked inferred. The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the needs table now lists `"origin"` after `"worktrees"`, as decision 0004's "Shell events" table does, and both say it is worked out only when a hook reads it. Both rows for `"repositories"` name the list guard's own `"list"`, `outward_list`'s before an edit and `outward_write`'s before a shell command, as decision 0004's amended row says. The `outward_write` row drops "marking a pull request ready" from the allow list, as decision 0004's changed G4 bullet and its L6 paragraph do. The `review_gate` row's conditions for an agent's `ws.py merge`, the policy naming this repository's origin `agent`, the outward-write list naming it and this repository's `ws.py`, match decision 0004's L6 paragraph, and the row says that decision 0023 names the spellings that get past it. Verified, by reading the pages. That decision 0023 names them under "What it gave up" is inferred: the file is not in this folder.
- step: the page's instructions for adding a part are unchanged. The `merge_policy` setting the `review_gate` row names is a person's to set, as the plan's L6 section says, and its form is decision 0023's, which the row links. Verified: the row and the plan. Inferred: what decision 0023 says.
- trigger: the page's purpose line and **In short** line are unchanged and still fit. Verified.
- enforcement: the changed rows describe what a part refuses or what the runner adds; the change adds no must or never of its own. Verified.
- placement: each change sits in the table that already held that part's or fact's row. Verified.
- eval-case: the page is unproven, with `prove-by: M4`. Verified.
