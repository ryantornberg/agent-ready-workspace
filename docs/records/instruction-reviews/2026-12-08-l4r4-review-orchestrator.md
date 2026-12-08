---
kind: record
last-reviewed: 2026-12-08
covers: docs/playbooks/review-orchestrator.md
reviewed-at: 2a506ff, with the uncommitted change of the M4 slice L4 author
---

# Instruction review: docs/playbooks/review-orchestrator.md

This records the instruction review of the review orchestrator's new form for a re-check's reply, for the author of M4 slice L4.

**In short:** 1 finding, blocking: 1 contradiction.

## Scope

In scope: the uncommitted diff against 2a506ff to this page, in `.dispatch/change.diff`. It changes:

- "Collecting", the paragraph on when a dimension is complete: a re-check gives each row one line in the form `row 23 | confirmed | evidence`, and the verdict is read from the second field alone;
- "The re-check template", the printed text: the same form, what a verdict may hold, what to do with a fault fixed in part, and one line per row.

The rest of the page was read for lines that disagree with these, mainly steps 7 and 9, "The round", "The template files" and "Rules".

Read in the working folder, which holds 2a506ff: `wslib/collect.py` (`cells`, `_plain`, `judge`, `recheck_rows`, `_judge_recheck`), `wslib/dispatch.py` (`load_template`, `replied`), `wslib/dispatch_template.py`, `wslib/templates/review-recheck.txt`, `parts/dispatch_templates.py`, its entry in `workspace.json`, and the re-check tests of `tests/test_review_collect.py`. Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/code-review.md`, `docs/orchestration.md`, `docs/procedure-endings.md`, `docs/playbooks/instruction-review.md`, the re-check rows of `docs/records/defects.md`, and the page's earlier record `2026-12-08-l4r3-review-orchestrator.md`.

The session had no shell, so the reviewer ran nothing. The stop gate ran `python3 ws.py check` when the session first ended, and finding 1 uses its output. Other evidence marked verified was read in the files named. The folder holds no uncommitted file but this page, so a change to the template file that the author has not committed was not seen.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "The re-check template", beside "The template files" and the Rules row on printed templates | Blocking. The page says `wslib/templates/review-recheck.txt` holds the printed text, and that a page prints a template file word for word. At 2a506ff the file still holds the older text: "Reply with one line per row: its number, confirmed or reopened, the guarding test, and the evidence, marked verified or inferred.", then "Put the verdict right after the number, and use neither word again in that line." The page now prints four other lines there. Two things follow. The `dispatch_templates` check fails on this page. And a dispatch sends the file, not the page, so the re-check's session is never told to use bars, while `_judge_recheck` at 2a506ff already refuses a line without them, such as `row 23, confirmed, test_x, verified`. The one retry gets the same text and can fail the same way, which leaves the re-check not complete at that tip. Put the four printed lines in the template file, and commit the file no later than this page. If the author already holds that edit uncommitted, commit the two together. Verified, read: the printed block, the template file, `run` in `parts/dispatch_templates.py`, which compares the two character for character, `load_template`, `_judge_recheck`, and the test case that refuses the line with commas. Verified, from the stop gate's run of `python3 ws.py check` in this folder: `dispatch_templates` fails this page, "with a difference at its line 7". Inferred: that a session sent the older text writes a line without bars. | fixed: the template file holds the four printed lines, in the same commit as the page |

## Checked with no finding

- step: the form can be followed as printed. It names the three fields, the two words a verdict may be, what to write for a fault fixed in part, and that rows sharing a cause still get a line each. Step 9's output, each row confirmed or reopened as a new row, covers a partial fix, which the template sends to `reopened`. Verified, read.
- trigger: the diff changes no purpose line, **In short** line, index row or condition for running the playbook. Verified, read.
- enforcement: the "Collecting" paragraph matches `_judge_recheck`. The second field must be one of the two words alone, markdown around a field is stripped, the evidence must hold text and is never read for a verdict, and a missing or second line for a row refuses the reply. `replied` judges a dispatched re-check by the same function, as step 7 says. Tests in `tests/test_review_collect.py` cover each of these. Verified, read. Inferred: the tests pass; not run. The false statement that the printed template is the file's text is finding 1, and is not counted again here.
- placement: the reply's form sits in the template, and how the collector judges it sits in "Collecting". The diff restates no rule of `docs/procedure-endings.md`, and the page is not in the always-loaded layer. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M6`. Verified, read.
