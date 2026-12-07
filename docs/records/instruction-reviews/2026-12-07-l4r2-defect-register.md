---
kind: record
last-reviewed: 2026-12-07
covers: docs/templates/defect-register.md
reviewed-at: 084037e, with the uncommitted change of the M4 slice L4 author
---

# Instruction review: docs/templates/defect-register.md

This records the instruction review of M4 slice L4's latest change to the defect register template, for its author and whoever settles its findings.

**In short:** no findings.

## Scope

In scope: the uncommitted diff against 084037e to this page, in `.dispatch/change.diff`. It changes the last sentence of the review orchestrator's bullet under "When to add a row": `python3 ws.py defects check` also fails a deferred finding whose row is not yet committed, so the row is committed first. The rest of the page was read for lines the change makes stale, "Where it lives", "Filling it in" and the rules table among them.

Read in the working folder, which holds 084037e: `wslib/defects.py` (`register`, `quoted`, `deferred_problem`, `newest_record`, `check`), `wslib/mark.py` (`LEFT_OUT`, `declined_without_home`, `refusals`), `tests/test_finding_lifecycle.py` (`DeferredRowTests`) and `docs/records/defects.md`. Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/procedure-endings.md`, and `docs/playbooks/review-orchestrator.md` ("The mark", "The finding lifecycle").

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a test would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: `register` reads `docs/records/defects.md` with `git show` at HEAD, so an uncommitted row is missing to `deferred_problem`, as the sentence says. The finding lifecycle, which the sentence links, says the same: add the row and commit it first. The "Reconciling" line, that `defects check` reads only whether a deferred finding names an open row, still holds. Verified, read.
- step: the row can be committed first as told. "Where it lives" says to add it with the edit tools and commit as procedure endings says, which on a branch under review means on the branch checked out. `docs/records/` is a record path, so that commit does not undo the review of the commit before it. The example quotes the Where cell of an open row of the register, once backticks are dropped. Verified, read.
- trigger: the purpose line, the **In short** line and the bullet's opening, which says when a deferred finding gets a row, are unchanged. Verified, read.
- enforcement: "commit the row first" states what holds it, `python3 ws.py defects check`, and `test_defects_check_reads_the_register_as_head_holds_it` fails a deferral to an uncommitted row and passes it once committed. `review mark` refuses the same row, as the linked lifecycle says. Verified, read. Inferred: the test passes; not run.
- placement: the sentence gives the consequence for whoever adds the row and links the finding lifecycle, which owns the rule. How to commit is linked to procedure endings, not restated. Verified, read.
- eval-case: the page is a template, which carries no proof mark. The behavior it points to, deferring a finding, sits on the review orchestrator, which is unproven with `prove-by: M6`. Verified, read.
