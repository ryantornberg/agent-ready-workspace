---
kind: record
last-reviewed: 2026-12-08
covers: docs/decisions/0024-teach-back.md
reviewed-at: f4390e2
---

# Instruction review: docs/decisions/0024-teach-back.md

This records the instruction review of decision 0024 as M4 slice L5 joins main at db61276, for the slice's author.

**In short:** no findings.

## Scope

In scope: the whole record, which main does not hold yet. The sentence on the merge policy's gate was read most closely, since slice L6 reached main first and the gate now reads this mark.

Read beside it: `AGENTS.md`, `INDEX.md`, the decision record template, decision 0023, the teach-back playbook, the review orchestrator, the README's limits, and slices L5 and L6 of M4's plan. Code read: `wslib/teachback.py`, `wslib/mark.py` (`mark_path`, `marks`, `walk`, `teach_back`, `gate`, `_teach_back`), `wslib/dispatch.py` (`dispatch`, `_start`, `_run`, `replied`), both `teach-back-*.txt` templates, and the test names in `tests/test_teach_back.py`.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the gate asks `read` before `ws.py ready` publishes in a `person` repository, as the record and decision 0023 both say. The mark's file name, the refusal of a second plan at one commit, the new sessions for each try and the one retry match the code. The review mark's reader takes only `<12 characters>.json`, so the two marks share a folder and neither reads the other. Verified, read. The record is new to main, so its text is not yet a frozen one that needs an amendment.
- step: the record asks no step of an agent; the functions and pages it names exist. Verified, read.
- trigger: the title states the decision, and the **In short** line sums up what the sections say. Verified, read.
- enforcement: `verify` checks both commit ids and each record's place before git or a file is read by them, as the record says, and tests of those names exist. Both templates carry `cap: no`, so a try does not count toward a pull request's cap. Verified, read. Inferred: the tests pass; not run.
- placement: the record holds the choices and their costs, the steps stay on the playbook, and the four sections are in the template's order. Verified, read.
- eval-case: the behavior asked of an agent is on the playbook, marked unproven with `prove-by: M6`. Verified, read.
