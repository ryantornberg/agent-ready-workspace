---
kind: record
last-reviewed: 2026-12-07
covers: README.md
reviewed-at: 67d9a95, with the uncommitted change of the merge of main at fe788c7
---

# Instruction review: README.md

This records the review of the README as the second merge of main into m4/l3-ci joins it, for the branch's author.

**In short:** no findings.

## Scope

In scope: the join only, in the working tree of the merge of fe788c7 into 67d9a95, not yet committed. A fault one side holds alone is out of scope.

- `git diff HEAD -- README.md` shows what main brings: one row of the rules table, for the `lifecycle_map` check.
- `git diff MERGE_HEAD -- README.md` shows what the branch brings: CI's reach in the `commit_subject` and `review_trailer` rows, the paragraph on what the commit check and CI read, and the limits on the review mark, the base's engine, a change of base, the mark's format, `review_gate`, `evals/grade.py` and review dates.

Read beside it: `.github/workflows/ci.yml`, `parts/lifecycle_map.py`, the `lifecycle_map` entry in `workspace.json`, `first_push_base` and `command_check` in `wslib/runner.py`, and main's changes to the pages under `docs/`.

Run in that tree, verified: `python3 ws.py check`, exit 0 with one unrelated `eval_record` warning; `python3 ws.py check --phase ci --changed-from HEAD`, exit 0; `python3 ws.py selftest`, exit 0; `tests.test_review_mark`, 90 tests, OK.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: main's row gives "Commit, CI" as when `lifecycle_map` runs. The branch's paragraph says CI runs the same checks as the commit, with `deny_list` the one exception. Both hold: `lifecycle_map` sets no phase of its own, and it needs no private list. It reads the snapshot it is given and no history, so the paragraph's count of git processes still holds. It judges the whole tree, not the changed files, so the branch's text on what a push is compared with says nothing about it. Verified, read and run.
- step: main's row adds a link to the lifecycle map and no command. The link resolves. Verified, run.
- trigger: neither side changes the page's opening lines. Verified, read.
- enforcement: main's row names a check the manifest uses, and its 16 cases pass. Its claim matches the part. The branch's CI sentences are not made stale: main's side changes nothing in `.github/`, `wslib/runner.py`, `wslib/mark.py` or `wslib/merge.py`. Verified, read and run.
- placement: the new row sits in the rules table with the other page checks, and repeats no sentence of the branch's. Verified, read.
- eval-case: the join asks no new behavior of an agent on this page. Verified, read.
