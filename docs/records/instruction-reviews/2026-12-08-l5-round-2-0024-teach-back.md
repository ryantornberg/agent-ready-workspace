---
kind: record
last-reviewed: 2026-12-08
covers: docs/decisions/0024-teach-back.md
reviewed-at: 12480c4, with the uncommitted change of the M4 slice L5 author
---

# Instruction review: docs/decisions/0024-teach-back.md

This records the instruction review of decision 0024's lines on explaining a plan again and on two new limits, for the slice's author.

**In short:** no findings.

## Scope

In scope: the uncommitted diff against 12480c4 to this page, in `.dispatch/change.diff`. It rewrites the end of the bullet on the mark's file under "Decision", and adds two bullets to "What it gave up": a pass on one plan stands for the whole head, and the default branch must be called `main`. The rest of the record was read for agreement with them.

Read beside it: `AGENTS.md`, `INDEX.md`, the decision record template, decision 0023, the teach-back playbook, the README's limits, and the page's record `2026-12-08-l5-join-0024-teach-back.md`. Code read: `wslib/teachback.py`, `wslib/mark.py` (`main_ref`, `merge_base`, `left_out`, `fingerprint`, `walk`), and `RunTests` and `ReadTests` in `tests/test_teach_back.py`.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: `run` refuses when the mark at HEAD's own path is a pass. With `--plan` it asks nothing more, and without one it refuses a head that already reads `passed`. That is what the bullet says, and the playbook agrees. With neither `origin/main` nor `main`, `main_ref` gives nothing, so `run` stops before it asks for any words, as the new limit says. The record is new to main, as its last review noted, so its text needs no amendment paragraph yet. Verified, read.
- step: the record asks no step of an agent. For a `person` repository with no `main` it gives the way on: a person publishes on GitHub. Verified, read.
- trigger: the title and the **In short** line still sum up the decision. Verified, read.
- enforcement: tests hold the waiting second plan, the same plan explained again after its mark is committed, the pass that is never written over, and the change with no plan that is not graded twice. Verified, read. Inferred: the tests pass; not run.
- placement: both new bullets are costs, and sit under "What it gave up". That the playbook does not carry the limit on the branch's name is a finding in the playbook's own record, `2026-12-08-l5-round-2-teach-back.md`. Verified, read.
- eval-case: the behavior asked of an agent is on the playbook, marked unproven with `prove-by: M6`. Verified, read.
