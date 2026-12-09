---
kind: record
last-reviewed: 2026-12-07
covers: docs/decisions/0004-the-hook-contract.md
reviewed-at: 02aedf0, with the uncommitted change of the M4 slice L6 author
---

# Instruction review: docs/decisions/0004-the-hook-contract.md

This records the instruction review of M4 slice L6's round-2 change to decision 0004, for its author and whoever settles its findings.

**In short:** no findings.

## Scope

In scope: the uncommitted diff against 02aedf0 to this page, in `.dispatch/change.diff`. It rewrites the L6 amendment in the `"repositories"` row of "Shell events", which says whose `"list"` names the file, and the L6 part of the `review_gate` row of the exceptions table, which names what the part uses from `wslib.policy`. Read for agreement with them: the list of what a before-edit hook may declare, the rule on unresolved facts, "The outward-write guard" and the L6 amendment paragraph.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/parts.md`, `docs/decisions/0023-the-merge-policy.md`, `docs/layout.md`, `docs/templates/decision-record.md`. Code read at 02aedf0: `wslib/runner.py` (`_list_name`, `shell_event`, `_command_hook`), `wslib/shellfacts.py` (`list_name`, `repositories`, `list_entries`), `wslib/policy.py`, `wslib/merge.py` (`merge_policy`), `parts/review_gate.py`, the `NEEDS` and `"list"` lines of `parts/outward_write.py` and `parts/outward_list.py`, `workspace.json`, and `ListFileTests` in `tests/test_merge_policy.py`. The reviewer had no shell and ran no command, test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the `"repositories"` row matches `_list_name`, which reads `"list"` only from `outward_write` and `outward_list`, and each event loads only the one that belongs to it. A guard that sets no `"list"` gives the default the row's first sentence names. A `"list"` that is not text gives an empty list and `unresolved`. `docs/parts.md` says the same of both events. The `review_gate` row matches the part, which uses `policy.read` and `policy.AGENT` and no longer names `place`; `wslib/policy.py` imports only `gitrules`. Verified, read.
- step: the amendments ask no step of an agent, and each name they give exists. Verified, read.
- trigger: the title and the **In short** line are unchanged, and the change does not alter what that line sums up. Verified, read.
- enforcement: `test_before_a_shell_command_the_list_is_outward_write_s`, `test_before_an_edit_the_list_is_outward_list_s` and `test_a_list_that_is_not_text_names_no_file_and_lists_nothing` hold the row's rule, with another hook's own `"list"` set and, before a shell command, in both orders. Verified, read.
- placement: what a fact holds belongs in "Shell events", and what a part may import in the exceptions table. Each amendment carries its date and slice, as the decision record template asks. Verified, read.
- eval-case: the amendments ask no behavior of an agent; the runner and its tests hold them. Verified, read.
