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
