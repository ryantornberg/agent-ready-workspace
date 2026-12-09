---
kind: record
last-reviewed: 2026-12-07
covers: docs/parts.md
reviewed-at: 2a661bd
---

# Instruction review: docs/parts.md

This records the instruction review of the parts page as m4/l4 joins main at 3ba004b, for the branch's author.

**In short:** no findings.

## Scope

In scope: the diff against 3ba004b to this page, in `.dispatch/change.diff`, read against the text main holds. The diff adds one clause to the `review_gate` row of "The parts here": the review's own `ws.py` commands, which may name a record, include `ws.py defects check`. The `review_records`, `person_only`, `dispatch_templates` and `lifecycle_map` rows, the edit ledger's command table, and the paragraph under "Removing a part" that main's side changed were read for lines that disagree with it.

Read in the working folder: `OWN_COMMANDS` and the uses of `_own_command` in `parts/review_gate.py`, by search; the new case in `parts/review_gate.cases.json`; and, from the diff, `wslib/defects.py` and `command_defects` with its parser in `wslib/runner.py`. Pages read beside it: `AGENTS.md`, `INDEX.md`, `README.md`, `docs/playbooks/review-orchestrator.md`, and the page's earlier records `2026-12-05-l4r1-parts.md` and `2026-12-07-l3ci-join2-parts.md`.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command or a case would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: `OWN_COMMANDS` holds `("defects", "check")` beside the review's commands and `dispatch`, as the row says. The command only reads the findings record and the register, so the row's rule against writes to the records still holds. The edit ledger's table lists what `ws.py dispatch` and `ws.py review` record, and `defects check` writes no file, so it needs no row there. Main's paragraph on which older manifest decides the required parts is not touched by the clause: the branch adds no part. Verified, read.
- step: the row asks no action of an agent. `python3 ws.py defects check`, with `--record`, exists in `wslib/runner.py`, and the row's link names a heading the review orchestrator holds. Verified, read.
- trigger: the purpose line and the **In short** line are unchanged, and `INDEX.md` still routes a refusal named by its part to "The parts here". Verified, read.
- enforcement: the case "ws.py defects check --record with a findings record passes (M4 slice L4)" shows the new allowance. Verified, read. Inferred: the case passes; not run.
- placement: the clause sits on the row of the hook it describes, and the page is not in the always-loaded layer. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M4`. Verified, read.
