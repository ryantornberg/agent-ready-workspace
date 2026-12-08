---
kind: record
last-reviewed: 2026-12-07
covers: docs/playbooks/review-orchestrator.md
reviewed-at: 67d9a95, with the uncommitted change of the merge of main at fe788c7
---

# Instruction review: docs/playbooks/review-orchestrator.md

This records the review of the review orchestrator as the second merge of main into m4/l3-ci joins it, for the branch's author.

**In short:** no findings.

## Scope

In scope: the join only, in the working tree of the merge of fe788c7 into 67d9a95, not yet committed. A fault one side holds alone is out of scope.

- `git diff HEAD` on the page shows what main brings: "The template files" names the outside check's template, and says `ws.py dispatch` refuses a template whose `shell: yes` line says its session needs a shell.
- `git diff MERGE_HEAD` on the page shows what the branch brings: the gate paragraph under "The mark" says CI runs the gate's mark check on each pull request, with the base commit's engine, before the pull request's own code, and that CI does not refuse a range that changes `.github/workflows/`.

Read beside it: `.github/workflows/ci.yml`, `wslib/dispatch.py`, `wslib/dispatch_template.py`, the files in `wslib/templates/`, and main's changes to `docs/playbooks/red-team-review.md`.

Run in that tree, verified: `python3 ws.py check`, exit 0 with one unrelated `eval_record` warning; `tests.test_dispatch` and `tests.test_kit`, 108 tests, OK; `tests.test_review_mark`, 90 tests, OK.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the branch's paragraph is about the gate, and main's is about the dispatch. CI starts no dispatch, and the gate reads no template's `shell` line, so neither sentence bears on the other. Main's "a dispatched session never has" a shell agrees with the round's step 4, which both sides hold. Verified, read.
- step: main's two links into the red team review resolve, and `ws.py review gate` exists with the options CI gives it. Verified, run.
- trigger: neither side changes the purpose line or the **In short** line. Verified, read.
- enforcement: `wslib/dispatch.py` refuses a `shell: yes` template before anything starts, and a test in `tests/test_dispatch.py` holds that. `ci.yml` runs the gate on pull requests only, from the base's engine, before the unit tests; main's side does not change that file, `wslib/mark.py` or `wslib/merge.py`. Verified, read and run.
- placement: the two changes sit in separate sections, and neither repeats the other. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M6`. Verified, read.
