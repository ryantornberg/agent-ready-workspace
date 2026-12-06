---
kind: record
last-reviewed: 2026-12-05
covers: docs/decisions/0004-the-hook-contract.md
reviewed-at: 04c6800, with the uncommitted change of the M4 slice L6 author
---

# Instruction review: docs/decisions/0004-the-hook-contract.md

This records the instruction review of M4 slice L6's amendment to decision 0004, for its author and whoever settles its findings.

**In short:** 3 findings, none blocking: 1 contradiction, 1 enforcement, 1 placement.

## Scope

In scope: the uncommitted diff against 04c6800 to this page. It amends the `"worktrees"` row of the shell facts with `origin`, the `review_gate` row of the import exceptions with `wslib.policy`, the G4 bullet on the gh allow list, and adds a dated amendment paragraph for slice L6. The rest of the page was read for its order of amendments and the earlier L3 paragraph on `gh pr ready`.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/decisions/0023-the-merge-policy.md`, `docs/parts.md`. Code read at 04c6800: `parts/review_gate.py` (`NEEDS`, `_merges`), `wslib/policy.py`, `wslib/runner.py` where it sets `origin`, `parts/outward_write.py` where `pr ready` left the list, `parts/outward_write.cases.json` (the `gh pr ready` cases), and `tests/test_core.py`, the test that holds parts' imports to this record's table. The reviewer had no shell and ran no test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | The amendment of 2026-12-05, M4 slice L6 | Not blocking. It says `review_gate` "refuses an agent's `ws.py merge` unless the `merge_policy` in its manifest entry names this repository's origin `agent` and the outward-write list names it". The hook has a third condition: the `ws.py` must be the one at the top of a working copy of this repository, and any other reads as `person` and is refused. Decision 0023 ("The hook reads one repository") and the `review_gate` row of `docs/parts.md` both state it. Verified, read: `parts/review_gate.py` `_merges` returns a refusal when `_here` is false, before it reads the policy. | fixed: the amendment names the third condition, the `ws.py` at the top of a working copy of this repository |
| 2 | enforcement | "What a part may read and import": the `review_gate` row | Not blocking. The amendment grants "`wslib.policy`, `read`, which says whether the merge policy names a repository `agent`; it reads no file and starts nothing". The test that holds this table, `tests/test_core.py`, grants by module name: it collects every backticked name in the row and compares it with the modules a part imports, so the part gets all of `wslib.policy`, not `read` alone. That module imports `subprocess`, and its `origin` and `at_commit` start git, through `wslib.merge` for `origin`. So the row's narrowing to `read` is not enforced, unlike the `dispatch_templates` row, whose module "imports only `re`, and starts nothing". Either the row says the module holds process code the part does not call, or `read` moves to a module with no process code. Verified, read: `wslib/policy.py`, `tests/test_core.py`. | fixed: the row now says the part calls only `read`, that the module's `origin` and `at_commit` start git for the commands, and that the test grants a whole module, so it does not hold the narrowing |
| 3 | placement | The dated amendments under "Decision" | Not blocking. The amendment of 2026-12-05, M4 slice L6, is placed before the amendment of 2026-12-01, M4's review-loop fix; every other amendment on the page runs in date order, so a reader looking for the newest reads past it. Verified, read. | fixed: the amendment moved after the one of 2026-12-01 |

## Checked with no finding

- step: the amendment asks no step of an agent; the facts it names exist: `"worktrees"` gives `origin` from `policy.origin` (`wslib/runner.py`), `review_gate` declares `"worktrees"` and `"repositories"` in `NEEDS`, and `gh pr ready` on a listed repository is refused by `outward_write`, with a case for it. Verified, read.
- trigger: the page's **In short** is unchanged; the merge policy is a part of decision 0023, which the amendment links, so 0004's opening need not name it. Verified, read.
- enforcement, apart from finding 2: the amendment's claim that `outward_write`'s allow list no longer holds `gh pr ready` is held by the case "gh pr ready on the listed repository is refused: an agent publishes with ws.py ready (M4 slice L6)". Verified, read.
