---
kind: record
last-reviewed: 2026-12-07
covers: docs/parts.md
reviewed-at: 67d9a95, with the uncommitted change of the merge of main at fe788c7
---

# Instruction review: docs/parts.md

This records the review of the parts page as the second merge of main into m4/l3-ci joins it, for the branch's author.

**In short:** no findings.

## Scope

In scope: the join only, in the working tree of the merge of fe788c7 into 67d9a95, not yet committed. A fault one side holds alone is out of scope.

- `git diff HEAD -- docs/parts.md` shows what main brings: the `lifecycle_map` row under "The parts here".
- `git diff MERGE_HEAD -- docs/parts.md` shows what the branch brings: the paragraph on which older manifest decides the required parts, for a push that creates main, a branch's first push, and a force push.

Read beside it: `parts/lifecycle_map.py` and its cases, `workspace.json`, `first_push_base` and `command_check` in `wslib/runner.py`, `required_parts` in `wslib/parts.py`, and `.github/workflows/ci.yml`.

Run in that tree, verified: `python3 ws.py check`, exit 0 with one unrelated `eval_record` warning; `python3 ws.py check --phase ci --changed-from HEAD`, exit 0; `python3 ws.py selftest`, exit 0; `tests.test_review_mark`, which holds the cases of `first_push_base`, 90 tests, OK.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the branch's paragraph is about which parts the manifest must keep, and main's row is about what one part fails. Neither makes a claim about the other. Main's new part is an ordinary manifest entry, so the paragraph covers it as it stands: the older manifest does not name it, which is no failure, and once main holds it, it is required like the rest. Verified, read and run.
- step: neither side adds a command. The new row's link resolves. Verified, run.
- trigger: neither side changes the purpose line or the **In short** line. Verified, read.
- enforcement: main's row matches the part: a lane page counts, a link to a section counts, a row that links a path under `archive/` fails, a tombstone passes and a missing map fails. The branch's paragraph matches `first_push_base`, `required_parts` and `command_check`, which main's side does not change. Verified, read and run.
- placement: each side's text sits in its own section, and neither repeats the other. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M4`. Verified, read.
