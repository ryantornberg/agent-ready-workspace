---
kind: record
last-reviewed: 2026-12-08
covers: docs/parts.md
reviewed-at: fc38ad7
---

# Instruction review: docs/parts.md

This records the instruction review of the parts page as M4 slice L6 joins main at ea5fdb1, for the slice's author.

**In short:** no findings.

## Scope

In scope: the diff against ea5fdb1 to this page, in `.dispatch/change.diff`. It changes:

- the needs table under "A hook": the `before-edit` `"repositories"` row, and the `before-shell` row, which gains `"origin"` and says whose `"list"` names the outward-write list;
- the `review_gate` row of "The parts here": an agent's `ws.py merge`, the `merge_policy` setting, and where the spellings that get past the check are named;
- the `outward_write` row: marking a pull request ready is no longer on the allow list.

The `review_gate` row was also read for the text slice L4 brought to main, on `ws.py defects check`, and the `review_records`, `outward_list` and `person_only` rows for agreement.

Read beside it: `AGENTS.md`, `INDEX.md`, `README.md`, decision 0023, decision 0004 as the diff shows it, `docs/changing-the-machinery.md`, the defect register's rows on slice L6, and the page's earlier records `2026-12-07-l6r2-parts.md` and `2026-12-07-l6-merge-parts.md`. Code read: `parts/review_gate.py`, the case names in `parts/review_gate.cases.json` and `parts/outward_write.cases.json`, `wslib/wscalls.py`, `kit/kit.json`, the three parts' entries in `workspace.json`, the test names in `tests/test_merge_policy.py`, and, from the diff, `parts/outward_write.py`, `wslib/runner.py`, `wslib/parts.py`, `wslib/policy.py` and `wslib/shellfacts.py`.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named.

Known already, and not recorded again: an `outward_write` entry that names the part by its path makes the hook and the commands read different lists, and a `"list"` that is not text crashes two hooks. Both are open rows of the defect register about the code, and no entry here has either form.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the rows match the code after the join. `_list_name` reads the `"list"` of `outward_write` before a shell command and of `outward_list` before an edit. `"origin"` is a before-shell need, worked out only when a hook reads it. `_merges` applies the row's three conditions and judges a computed command word as `merge`. `OWN_COMMANDS` holds `defects check`, so slice L4's clause still stands beside the new one. `ALLOWED` in `parts/outward_write.py` holds no `pr ready`. Verified, read.
- step: the rows ask no step of an agent. The pointer to decision 0023, "What it gave up", now leads to a page an instance also gets, which settles finding 1 of `2026-12-07-l6-merge-parts.md`. That section names the three spellings and points to the runners under "Options rejected". Verified, read: the decision, and `kit/kit.json`, which syncs `docs/` but for the paths it lists first.
- trigger: the purpose line, the **In short** line and the headings are unchanged. Verified, read.
- enforcement: the refusals the `review_gate` row adds each have a case: no entry, a `person` entry, an `agent` entry the outward-write list does not name, a `ws.py` outside this repository, and a command word from a variable. `outward_write` has a case that refuses `gh pr ready` on the listed repository. Two tests in `tests/test_merge_policy.py` are named for the two rows on whose list is read. Verified, read: the names. Inferred: the cases and tests pass; not run.
- placement: what a part refuses, its settings and the facts a hook may declare belong in these tables, and the reasons stay in decisions 0004 and 0023. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M4`. Verified, read.
