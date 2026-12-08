---
kind: record
last-reviewed: 2026-12-07
covers: docs/playbooks/review-orchestrator.md
reviewed-at: 2a661bd
---

# Instruction review: docs/playbooks/review-orchestrator.md

This records the instruction review of the review orchestrator as m4/l4 joins main at 3ba004b, for the branch's author.

**In short:** no findings.

## Scope

In scope: the diff against 3ba004b to this page, in `.dispatch/change.diff`, read against the text main holds. The diff changes:

- the purpose line and the **In short** line;
- the defect register row, and two new rows, of "What exists today and what is planned";
- step 10's report paragraph, and the paragraph after the steps on settling findings and when the rounds end;
- the conditions of `review mark` on fixed, declined and deferred rows;
- the new section "The finding lifecycle";
- the lines added to the dispatch and advisory templates, and the `review mark` row of "Rules".

Main's text read against it: the gate paragraph under "The mark", on CI's mark check and the base's engine; "The template files", on the outside check and `shell: yes`; and "A record about a branch" in `docs/procedure-endings.md`.

Read in the working folder: `wslib/mark.py`, `tests/test_finding_lifecycle.py`, `SETTLED` and `state` in `wslib/collect.py`, `wslib/templates/review-dimension.txt`, `wslib/templates/advisory-dimension.txt`, the gate steps of `.github/workflows/ci.yml` by search, and, from the diff, `wslib/defects.py`, `wslib/collect.py` (`shown`, `report`) and `wslib/runner.py` (`command_defects`). Pages read beside it: `AGENTS.md`, `INDEX.md`, `README.md`, `docs/orchestration.md`, `docs/procedure-endings.md`, `docs/templates/defect-register.md`, `docs/records/defects.md`, and the page's earlier records `2026-12-05-l4-review-orchestrator.md`, `2026-12-07-l4r2-review-orchestrator.md`, `2026-12-05-l7-fixes-review-orchestrator.md` and `2026-12-07-l3ci-join2-review-orchestrator.md`.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command or a test would do is marked inferred.

Known already, and not recorded again: the `INDEX.md` row for this page names no settling of findings, which finding 6 of `2026-12-05-l4-review-orchestrator.md` leaves for M4 slice Z, since an edit to `INDEX.md` needs an eval run. A register row closed after the mark, two register rows with one Where cell, and a standard's name read as a tracker key are open rows of the defect register.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the branch's conditions are for writing a mark, and main's gate paragraph is about reading one. `gate` and `verify` in `wslib/mark.py` judge no disposition, so neither text bears on the other. The fix, decline and deferral rules agree between "The finding lifecycle", "The mark" and the code. The direction rule agrees with "Limits" in `docs/orchestration.md`, which links it. Verified, read.
- step: a deferral needs its register row committed first. `docs/procedure-endings.md` as main holds it allows that on the branch: the commit changes only a record path, so the reviewed commit can still be marked, and the push in the mark's order carries it. `python3 ws.py defects check` and its `--record` exist, and a detached checkout is told to give `--record`. Verified, read. Inferred: the sequence as a whole; not run.
- trigger: the purpose line names the author as well as the reviewer, and the **In short** line says what the author does between rounds. Main's side leaves both as the branch wrote them. Verified, read.
- enforcement: the printed dispatch and advisory templates match their files line for line after the `---` line, so the tag on the template's row holds. `tests/test_finding_lifecycle.py` and `tests/test_review_mark.py` hold the mark's refusals that the rules name. Verified, read. Inferred: `dispatch_templates` and the tests pass; not run.
- placement: the forms a disposition takes sit in "The finding lifecycle", and the other sections link it. No rule of `docs/procedure-endings.md` is newly restated by the diff, and the page is not in the always-loaded layer. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M6`. Verified, read.
