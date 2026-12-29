---
kind: record
last-reviewed: 2026-12-08
covers: README.md
reviewed-at: f4390e2
---

# Instruction review: README.md

This records the instruction review of the README as M4 slice L5 joins main at db61276, for the slice's author.

**In short:** 1 finding, not blocking: 1 contradiction.

## Scope

In scope: the diff against db61276 to this page, in `.dispatch/change.diff`. It changes:

- in "What is checked, and by what": the row on wrappers, a new row on the teach-back mark, and the row on commands only a person runs;
- in "Proven and unproven pages": a row for teach-back;
- in "Limits": the end of the bullet on the merge policy's hook, a new bullet on the teach-back mark, and the bullet on `person_only`.

The rest of "What is checked, and by what", "Use it for your own team", and the limits on the review, its mark and the dispatch were read for lines the branch makes false.

Read beside it: `AGENTS.md`, `INDEX.md`, decisions 0023 and 0024, the teach-back playbook, the open rows of `docs/records/defects.md` dated 2026-12-08, and the page's record `2026-12-08-l6-join-readme.md`. Code read: `wslib/teachback.py`, `wslib/merge.py`, `wslib/mark.py` (`teach_back`, `gate`, `_teach_back`), `wslib/dispatch.py` (`run_session`, `kill_group`, `dispatch`, `_run`), `wslib/review.py` (`not_a_person`, and where the round starts its sessions), and `tests/test_teach_back.py`, in part.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "Limits": "Ctrl-C or a kill can leave a reviewer running" | Not blocking. The bullet says a dispatch stopped with Ctrl-C "does not stop the reviewer session it started", and that the dispatch removes the worktree "while the reviewer still runs". This branch makes that false for a single dispatch: `run_session` now calls `kill_group` in a `finally`, so an interrupt kills the session's whole process group before the record is written as `failed`. The fix came from row 6 of the review of `f8b9f36`, and the bullet was not changed with it. A reader would look for a stray session that is gone. Two parts still hold: `kill` or `SIGKILL` of the dispatch runs no such cleanup, and after Ctrl-C the record says `failed`. Limit the bullet to those, and say what Ctrl-C does now. Check `review round` before you write it: it starts its sessions in a thread pool, and Python raises the interrupt in the main thread only, so a round may still leave its reviewers running for a time. Verified, read: the bullet, `run_session`, `_run`, the pool in `wslib/review.py`, and `test_a_person_who_stops_leaves_no_session_running`, which expects the kill. Inferred: what a round does on Ctrl-C; not run. | fixed: the bullet now covers a killed dispatch, and says what one Ctrl-C does to a single dispatch and to a round. Checked: a thread pool like the round's, sent one interrupt, waited for its jobs to end |

## Checked with no finding

- step: the change asks no new step of an agent. The commands, pages and test files it names exist, and "the bullet on `person_only`" still points at a bullet that says what the two references need. Verified, read.
- trigger: the page's opening and headings are unchanged, and the new bullet's bold lead names what it limits. Verified, read.
- enforcement: `tests/test_teach_back.py` holds that a pass needs the grader's transcript, and that the command refuses an agent and a pipe. All four person-only commands use one check for a person, as the two changed texts say of them. The rules row leaves out the Windows exception that the limits give; the defect register already holds that as an open row, so it is not counted again. Dropping the sentence on the time before slice L5 is right, since `teach_back` now reads the mark. Verified, read.
- placement: the rule sits in the checks table with links to its playbook and decision, and the known gaps sit under "Limits". The README is not in the always-loaded layer. Verified, read.
- eval-case: the change asks no new behavior of an agent. The behavior is the teach-back playbook's, which is marked unproven with `prove-by: M6`, as its new row here says. Verified, read.
