---
kind: record
last-reviewed: 2026-12-07
covers: docs/parts.md
reviewed-at: 49ee42d
---

# Instruction review: docs/parts.md

This records the instruction review of the parts page as M4 slice L6 leaves it after merging main, for its author.

**In short:** 1 finding, not blocking: 1 step.

## Scope

In scope: the diff against fe788c7 to this page, in `.dispatch/change.diff`. In the needs table under "A hook", it changes the `before-edit` `"repositories"` row and the `before-shell` row, which gains `"origin"`. In "The parts here", it adds an agent's `ws.py merge` and the `merge_policy` setting to the `review_gate` row, and drops marking a pull request ready from the `outward_write` row. The rest of the page was read for agreement, the `lifecycle_map` row that came from main included.

Read beside it: `AGENTS.md`, `INDEX.md`, `README.md`'s Limits, decisions 0004 and 0023 as the diff shows them, and the slice's earlier records of this page. Code read: `parts/review_gate.py`, the case names in `parts/review_gate.cases.json`, the allow list in `parts/outward_write.py`, `wslib/runner.py` (`_list_name`, `origin_fact`, and where `shell_event` sets `"repositories"`, `"worktrees"` and `"origin"`), `wslib/parts.py` (the needs a before-shell hook may declare), `wslib/shellfacts.py` (`list_name`), `wslib/policy.py`, `wslib/wscalls.py`, `workspace.json`'s `review_gate` entry, `kit/kit.json` and `kit/seed/README.md`. The reviewer had no shell and ran no command, test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "The parts here": the `review_gate` row | Not blocking. The row sends the reader to "the README's limits" for the spellings that get past the merge check. In an instance that place does not exist: the kit syncs this page, but gives the instance a README made from `kit/seed/README.md`, which has no Limits section. An instance is also where the check matters most, since its merge policy starts as `person`. Decision 0023 is synced, the row links it already, and its "What it gave up" names the three spellings a review found and points to the runners under "Options rejected". Point the clause there, or name both. Verified, read: `kit/kit.json`, the headings of `kit/seed/README.md`, decision 0023. The review orchestrator and other synced pages cite the README's limits too; those lines are older than this change and were not reviewed here. | fixed, in the merge of main at `ea5fdb1`: the row names decision 0023, "What it gave up", in place of the README |

## Checked with no finding

- contradiction: the rows match the code. `_list_name` reads the `"list"` of `outward_write` before a shell command and of `outward_list` before an edit. `"origin"` is a before-shell need, worked out only when a hook reads it. `_merges` applies the row's three conditions and judges a computed command word as `merge`. `outward_write`'s allow list no longer holds `gh pr ready`. `cap` and `merge_policy` are the settings the manifest entry holds. Verified, read.
- trigger: the purpose sentence, the **In short** line and the headings are unchanged. Verified, read.
- enforcement: the refusals the `review_gate` row adds have cases: `ws.py merge` with no entry, with a `person` entry, with an entry the outward-write list does not name, from a `ws.py` outside this repository, and a command word from a variable. Verified, read: the case names.
- placement: what a part refuses, its settings and the facts a hook may declare belong in these two tables, with the reasons left to decisions 0004 and 0023. Verified, read.
- eval-case: the page is marked `proof: unproven` with `prove-by: M4`. Verified, read: its front matter.
