---
kind: record
last-reviewed: 2026-12-05
covers: docs/decisions/0004-the-hook-contract.md
reviewed-at: 1101429, with the uncommitted change of the M4 slice L6 author
---

# Instruction review: docs/decisions/0004-the-hook-contract.md

This records the instruction review of M4 slice L6's round-1 change to decision 0004, for its author and whoever settles its findings.

**In short:** 1 finding, none blocking: 1 contradiction.

## Scope

In scope: the uncommitted diff against 1101429 to this page, in `.dispatch/change.diff`. It amends the `"repositories"` row of "Shell events" with the rule for which list file the fact reads, moves `origin` out of the `"worktrees"` row into a new `"origin"` row, rewrites the L6 part of the `review_gate` row of the exceptions table, and changes the L6 amendment paragraph to name the `"origin"` need and the rule for a computed command word. The rest of the page was read for what those lines must agree with: "Where the engine does the rest", the paragraph after the `targets` list, and the L3 amendment's labelled exception for the `"review"` fact.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/decisions/0023-the-merge-policy.md`, `docs/parts.md`. Code read at 1101429: `wslib/runner.py` (`_list_name`, `shell_event`, `origin_fact`), `wslib/shellfacts.py` (`list_name`, `repositories`, `list_entries`), `wslib/merge.py` (`repository`, `origin`, `merge_policy`), `wslib/gitcall.py` (`run`, `HOOK_VARIABLES`), `wslib/policy.py`, `wslib/parts.py` (the needs each event allows), `parts/review_gate.py` (`NEEDS`, `_ws`, `_command`, `_merges`), `parts/review_gate.cases.json`, `workspace.json`, `tests/test_merge_policy.py` and the exceptions test in `tests/test_core.py`. The reviewer had no shell and ran no test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "Shell events": the `"origin"` row | Not blocking. The row says the fact is read "from its own config file as `ws.py merge` reads it". That read is `merge.repository`, which starts `git config --local` with its own `subprocess.run`, its own 10-second limit and its own environment, not through `wslib/gitcall.py`. The page says "Git runs in `wslib/gitcall.py`" under "Where the engine does the rest", and that the facts are worked out "through `wslib/gitcall.py` and its time limit" after the `targets` list. The L3 amendment labels the same kind of exception for the `"review"` fact ("an exception to 'Where the engine does the rest'"); this row does not label its exception. The effect today is small, since `merge.git_environment` strips `gitcall.HOOK_VARIABLES` and turns off prompts, and a failure gives `None`, which reads as `person` and refuses. Either the row says it is an exception, or the fact reads the origin through `gitcall.run`. Verified, read: `wslib/runner.py` `origin_fact`, `wslib/merge.py` `origin` and `repository`, `wslib/gitcall.py` `run`. | fixed: the row labels the exception, as the `"review"` fact's amendment does, and says a failure reads as `person` |

## Checked with no finding

- step: the amendment asks no step of an agent. The names it gives exist: `"origin"` is a before-shell need in `wslib/parts.py` and in `review_gate`'s `NEEDS`; `wslib.policy` has `read` and `place` and imports only `gitrules`; `merge_policy` is in `wslib/merge.py`. Verified, read.
- trigger: the page's **In short** line and title are unchanged by the diff; the merge policy belongs to decision 0023, which the amendment links. Verified, read.
- enforcement: the `"repositories"` row's rule, the first `"list"` of a hook that needs the fact whatever their order, with `review_gate` taking `outward_write`'s, is held by `test_the_hook_s_list_is_the_one_a_hook_names_whatever_the_order`; the amendment's rule that a computed command word is judged as `merge` is held by the cases "ws.py with a command word from a variable in a person repository is refused" and "... passes where the policy is agent"; the `review_gate` row's grant of `wslib.policy` is read by the exceptions test in `tests/test_core.py`, which matches backticked module names in the row. Verified, read.
- placement: what a fact holds belongs in "Shell events", and the import grant in the exceptions table; the amendment paragraph says what changed and links decision 0023 for why. The amendments stay in date order. Verified, read.
- eval-case: a decision record asks no behavior of an agent directly; the hook and its cases hold what it decides. Verified, read.
