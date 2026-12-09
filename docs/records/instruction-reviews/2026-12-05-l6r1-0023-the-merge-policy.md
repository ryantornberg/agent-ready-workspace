---
kind: record
last-reviewed: 2026-12-05
covers: docs/decisions/0023-the-merge-policy.md
reviewed-at: 1101429, with the uncommitted change of the M4 slice L6 author
---

# Instruction review: docs/decisions/0023-the-merge-policy.md

This records the instruction review of M4 slice L6's round-1 change to decision 0023, for its author and whoever settles its findings.

**In short:** no findings.

## Scope

In scope: the uncommitted diff against 1101429 to this page, in `.dispatch/change.diff`. It changes three bullets: "Where it lives" now says `merge_policy` in `wslib/merge.py` reads the policy at a commit for the commands; "The hook reads one repository" names the `"origin"` fact, the rule for a command word the hook cannot read, and a shortened `--root`; and the git-call bullet of "What it gave up" adds `ws.py ready`'s two calls. The rest of the page was read for agreement with those bullets.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/decisions/0004-the-hook-contract.md`, `docs/parts.md`. Code read at 1101429: `wslib/policy.py`, `wslib/merge.py` (`repository`, `origin`, `_json_at`, `merge_policy`, `review_gate`), `wslib/mark.py` (`_teach_back`), `wslib/runner.py` (`origin_fact`, `_list_name`, the top-level `--root` option), `wslib/shellfacts.py` (`list_name`, `list_entries`), `parts/review_gate.py` (`_ws`, `_takes_value`, `_command`, `_merges`), `parts/review_gate.cases.json`, `workspace.json`, `tests/test_merge_policy.py`. The reviewer had no shell and ran no test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: each changed statement holds against the code and decision 0004. The hook calls `policy.read`; both commands call `merge.merge_policy`, which reads the manifest and the tracked list at the base and calls `policy.read`. The hook reads the origin through the `"origin"` fact (`runner.origin_fact`). A computed command word reads as `None` in `_command` and is judged as `merge` in `_merges`. `_takes_value` reads `--r`, `--ro`, `--roo` and `--root` as `--root`, which is all argparse can expand them to, since the parser's other top-level option, `--version`, starts otherwise. `ws.py merge`'s three more calls are the two `git cat-file` reads in `_json_at` and the `git config` read in `origin`; `ws.py ready`'s two are the list and the origin, since `_teach_back` passes the manifest the gate read. Decision 0004's L6 amendment says the same. Verified, read.
- step: the bullets ask no new step of an agent, and every name they give exists: `wslib/merge.py`'s `merge_policy`, the `"origin"` fact, `ws.py`'s `--root`. Verified, read.
- trigger: the title and **In short** line are unchanged by the diff. `INDEX.md` still has no row leading here; the earlier record of this page, `2026-12-05-l6-0023-the-merge-policy.md`, holds that finding, queued for slice Z, and this diff does not touch it. Verified, read.
- enforcement: the hook's rules the diff adds have cases: "ws.py with a command word from a variable in a person repository is refused", "ws.py --ro . merge, --root shortened as argparse reads it, in a person repository is refused" and "ws.py --r=. merge in a person repository is refused". The commands' reading at the base is held by `tests/test_merge_policy.py`, `test_an_agent_entry_counts_only_for_a_repository_the_base_s_list_names` among them. Verified, read.
- placement: the bullets say what was decided and what it costs; the hook's parsing details are one clause each, and the full rule is on the part and in decision 0004. Verified, read.
- eval-case: a decision record asks no behavior of an agent directly; the hook and the commands hold what it decides. Verified, read.
