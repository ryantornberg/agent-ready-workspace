---
kind: record
last-reviewed: 2026-12-01
covers: docs/changing-the-machinery.md
reviewed-at: 32f719e, with the uncommitted change of the m4/l3-ci author
---

# Instruction review: docs/changing-the-machinery.md

This records the instruction review of the m4/l3-ci branch's second change to the machinery page, for its author and whoever works down it.

**In short:** no findings.

## Scope

In scope: the uncommitted diff against 32f719e to this page, step 5 of "Steps". The whole page was read for lines the change makes stale, step 6 and the paragraph on `python3 ws.py merge NUMBER` among them.

Code read at 32f719e: `.github/workflows/ci.yml` (the `concurrency` group, the job's `name`, the review gate step), `wslib/merge.py` (its docstring on which runs count), `wslib/ci.py` (`parse_runs`), `tests/test_base_grade.py` (the workflow tests). Pages read beside it: `AGENTS.md`, `README.md` ("What is checked, and by what"), `docs/playbooks/review-orchestrator.md` ("The mark").

Run: `python3 -m unittest -b tests.test_base_grade`, 16 tests OK; `gh pr checks 76 --required`.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: "Only the pull request's run reports the check names the branch rule requires" matches the job's `name`, which is `check (OS, PYTHON)` on a pull request and `check on EVENT (OS, PYTHON)` otherwise. "A push run's jobs are named `check on push`" gives the prefix of `check on push (OS, PYTHON)`. Verified, read: `ci.yml`; run: `test_only_a_pull_request_run_reports_the_names_the_branch_rule_requires` passes. The paragraph on `ws.py merge`, "Only the pull request's own CI run counts", agrees. A push to main is not cancelled, so `wslib/ci.py`'s session notice still reads main's runs. Verified, read: the `concurrency` group gives a push to main a group of its own.
- step: the new sentence asks no new action. Step 5's order, push, review, mark, push the mark, then open a draft, still works when a newer push cancels the older push run, since only the pull request's run is read at merge. Verified, read.
- trigger: the change touches no purpose line, **In short** line or index row. Verified, read.
- enforcement: the branch rule requires the pull request's names on all three systems. Verified, run: `gh pr checks 76 --required` listed `check (macos-latest, 3.13)`, `check (macos-latest, 3.9)`, `check (ubuntu-latest, 3.13)`, `check (windows-latest, 3.13)` and `check (windows-latest, 3.9)`.
- placement: the sentence sits in the step where an agent first watches CI on its branch, and the README holds the wider description. Verified, read.
- eval-case: the change asks no new behavior of an agent. The page is marked unproven with `prove-by: M4`. Verified, read.
