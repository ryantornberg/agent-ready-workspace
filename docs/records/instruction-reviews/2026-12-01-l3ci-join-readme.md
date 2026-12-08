---
kind: record
last-reviewed: 2026-12-01
covers: README.md
reviewed-at: 56b471b
---

# Instruction review: README.md

This records the review of the README as the merge of main into m4/l3-ci joined it, for the branch's author.

**In short:** 1 finding, none blocking: 1 contradiction.

## Scope

In scope: the page at 56b471b, read against both parents. `git diff 56b471b^1 56b471b -- README.md` shows what main brought: four rows of the rules table (the `stale_pages` and `stale_pins` row, the `fast_forward` row, the `ci_notice` row and the `handoff_loader` row) now say a session `ws.py dispatch` starts runs no session-start hook. `git diff 56b471b^2 56b471b -- README.md` shows what the branch brought: the commit-check paragraph says a branch's first push and a force push are compared with the merge base with main; the limits on the review mark, the base engine, the mark's format and `review_gate` drop "once it lands" and say CI's mark step runs before the pull request's own code; the `evals/grade.py` limit describes CI's run of the base's copy; and the review-dates limit names only a push that creates main. The rest of the page was read for sentences the two sides now make stale together: every rules-table row that names where CI runs, and every row and limit that names CI, dispatch or session start.

Code read at 56b471b: `.github/workflows/ci.yml` and `cold-clone.yml`, `wslib/runner.py` (`first_push_base`, `command_commits`, `command_check`, the session-start handling of `WS_DISPATCH`), `wslib/dispatch.py` (`replied`), `wslib/mark.py` (the gate's `.github/workflows/` rule), `wslib/ci.py` and `parts/ci_notice.py`. Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/review-orchestrator.md`.

Run: `python3 ws.py check`, exit 0 with one unrelated `eval_record` warning. `python3 -m unittest -b tests.test_dispatch tests.test_review_collect`, 156 tests, OK. Verified.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | The rules table: the `commit_subject` row and the `review_trailer` row; the paragraph after the table on what the commit check reads | Not blocking. Both rows give CI's reach as "on every commit of a pull request and of a push to main". At 56b471b CI runs on every pushed branch: `ci.yml` triggers on `push: branches: ["**"]`, and the `ws.py check --commits` step runs on every event but the weekly schedule. The branch's own paragraph after the table now says so in effect ("A branch's first push, and a force push whose old tip the branch no longer holds, are compared with the merge base with main"), and its review-dates limit says "Any other push fails only on a stale page it edits". So the rows name a narrower reach than the paragraph and the workflow, and a reader of the rows alone would not expect a branch push to be judged by either check. Neither side of the merge touched the two rows; the branch's CI change left them behind, and the join puts them beside its new paragraph. "of every push" in place of "of a push to main" would match. The cold-clone row's "a push to main" is right and stays: `cold-clone.yml` still pushes on `main` only. Verified, read: `ci.yml` `on.push.branches` and the `--commits` step's `if`; `cold-clone.yml` `on.push.branches`. | fixed: both rows now say "of every push"; the cold-clone row is unchanged. |

## Checked with no finding

- step: the page's commands are unchanged by either side, and every link resolves, as `ws.py check` shows. The branch's claims hold at 56b471b: `first_push_base` judges a first push and a force push from the merge base with `origin/main` and keeps the given base only when main itself is created; `main` applies it to every `check --changed-from`; the gate and base-grade steps carry `if: github.event_name == 'pull_request'` and come before the first step that runs the tree's own code; the base-grade step skips when `evals/grade.py` is unchanged and fails when the base engine has no `wslib/base_grade.py`. Verified, read and run.
- contradiction, beyond finding 1: main's four session-start rows and the branch's CI limits make no claim about each other. The `ci_notice` row's "newest CI run on main" stays true now that branch pushes also run CI: `wslib/ci.py` lists runs with `--branch` set to the default branch and passes over pull-request runs. The runner drops every session-start hook when `WS_DISPATCH` is set, so main's four rows hold. No "once it lands" or "after M4 slice L3" wording is left on the page. Verified, read.
- trigger: the page's opening lines are unchanged by either side. Verified, read.
- enforcement: the gate's rule that a range changing `.github/workflows/` is refused only on publishing and merging matches `mark.py` (`if publishing and workflows`). The review row on completion still matches `dispatch.replied` and `collect.judge` under main's last-12-lines rule. Verified, read and run.
- placement: main's dispatch clause is repeated on four rows, one per hook, which is where a reader looks for what each hook does; the branch's CI text sits in the commit-check paragraph and the limits, where it was. Verified, read.
- eval-case: neither side asks new behavior of an agent on this page. Verified, read.
