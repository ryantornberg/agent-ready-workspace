---
kind: record
last-reviewed: 2026-12-05
covers: docs/templates/defect-register.md
reviewed-at: 0dd9722, with the uncommitted change of the M4 slice L4 author
---

# Instruction review: docs/templates/defect-register.md

This records the instruction review of M4 slice L4's change to the defect register template, for its author and whoever works down its findings.

**In short:** 1 finding, none blocking: 1 step.

## Scope

In scope: the uncommitted diff against cec5308 to this page. That is the review orchestrator's bullet under "When to add a row", which now says how a deferred finding quotes a row's Where cell and that `defects check` fails one whose row is closed or missing, and the "Reconciling" line under "Filling it in". The rest of the page was read for lines the change makes stale, the skeleton, the four states and the rules table among them.

Read in the working folder: `wslib/defects.py` (`QUOTED`, `plain`, `register`, `deferred_problem`), `wslib/mark.py` (`declined_without_home`), `tests/test_finding_lifecycle.py` (`DeferredRowTests`), `docs/records/defects.md`, and the diff in `.dispatch/change.diff`. Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/review-orchestrator.md` ("The finding lifecycle", "What exists today and what is planned").

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "When to add a row", the review orchestrator's bullet; "Filling it in", **Where** | Not blocking. The page says to quote a row's Where cell in straight double quotes, and its **Where** line asks for "the file and the method, class or heading". A heading is written in quotes, as in the open row `` `docs/orchestration.md`, "The binding" `` in `docs/records/defects.md`. `QUOTED` in `wslib/defects.py` takes a straight-quoted Where cell up to its first inner quote, so that row cannot be named as the page says. `defects check` and `review mark` then fail the deferral as "the Where cell of no row", and a decline that names the row finds no home. Curly quotes, which `QUOTED` also reads, hold the inner straight quotes, but the page does not mention them. Verified, read: the register row, `QUOTED`, `plain` and `deferred_problem`. Inferred: the split, traced through the pattern by hand, not run. | fixed: `wslib/defects.py` now finds a quoted Where cell whole, quotes inside it included, with a test on a cell that holds a heading's quoted name; the page says to quote the cell whole, in double quotes. |

## Checked with no finding

- contradiction: the example `deferred: defect register row "wslib/merge.py, ready"` names an open row of `docs/records/defects.md` once `plain` drops the backticks from `` `wslib/merge.py`, `ready` ``. A `filed` row stays in the open table, which `register` reads under the heading "Open", as the skeleton names it, so it passes. "Reconciling" now says `defects check` reads only the other direction, which matches `deferred_problem`. Verified, read.
- trigger: the purpose line and **In short** line are unchanged; the review orchestrator's "The finding lifecycle" links here for adding the row first. Verified, read.
- enforcement: the new "keep a row's Where cell as it was while a finding names it" states its own consequence, `defects check` failing the finding, which `deferred_problem` holds. The rules table is unchanged. Verified, read.
- placement: the deferral rule is stated on the review orchestrator and linked from here with one example, not restated in full. Verified, read.
- eval-case: decision 0006 gives a template no proof mark. The behavior this page points to, deferring a finding, sits on the review orchestrator, which is unproven with `prove-by: M6`. Verified, read.

## Re-check

A fresh session at the driver tier re-checked the page on 2026-12-05. It worked in a folder at faac11a that holds the pages as the author left them, with the change, `git diff cec5308` with the pages, in `.dispatch/change.diff`. Read: the page; from the diff, `wslib/defects.py` (`QUOTED`, `plain`, `register`, `quoted`, `deferred_problem`), `wslib/mark.py` (`declined_without_home`) and `tests/test_finding_lifecycle.py` (`DeferredRowTests`, `DeclinedRowTests`); `docs/records/defects.md`; and the review orchestrator's "The finding lifecycle". The session had no shell, so nothing was run.

| # | Verdict | Evidence |
|---|---|---|
| 1 | Settled. | `quoted` in `wslib/defects.py` now looks for each Where cell whole, as `"cell"` or in curly quotes, in the plain disposition, so it finds a cell that holds quotes of its own. Both `deferred_problem` and `declined_without_home` use it. `DeferredRowTests` holds `deferred: defect register row "docs/a.md, "The sum""` as passing. The page now says to quote the cell whole, "even when the cell holds quotes of its own". The open row `` `docs/orchestration.md`, "The binding" `` in `docs/records/defects.md` reads, once plain, as `docs/orchestration.md, "The binding"`, which that form matches. Verified, read. Inferred: the test passes; not run. |

What a fix broke: nothing found on this page. One code line for the code reviewer, not this page: when no row matches, `deferred_problem` still builds its "the Where cell of no row" message from `QUOTED`, which stops at the first inner quote. A deferral to a missing row whose cell holds a heading's name prints a cut quote, such as `"docs/orchestration.md, "`. Verified, read: `QUOTED` and the message. Inferred: the printed text.

What the first reading missed: nothing found on this page.

Author's disposition after the re-check, 2026-12-05: fixed, `QUOTED` in `wslib/defects.py` reads from the first quote to the last, so the refusal names a Where cell with inner quotes whole. No further re-check.
