---
kind: record
last-reviewed: 2026-12-08
covers: kit/seed/evals-README.md
reviewed-at: cd33433, with the uncommitted change of the H0b builder
---

# Instruction review: kit/seed/evals-README.md

This records the instruction review of slice H0b's later change to the kit's seed eval page, for its author and readers of the result.

**In short:** no findings. The paragraph now gives a tag for each half of the rule an instance adds back, and both tags are true.

## Scope

In scope: the last paragraph of "The gate", on the rule the kit leaves out of an instance's contract and the two tags it takes when added back. The rest of the page was read for statements the change makes false. It was read as an instance gets it, at `evals/README.md`. Read beside it: `AGENTS.md`, `INDEX.md`, `evals/README.md` as changed, decision 0006, `kit/kit.json`, `parts/rules.py`, `parts/eval_record.py` and the two cases the tags name in `parts/eval_record.cases.json`, `evals/run.py`, `evals/grade.py`, the contract's test in `tests/test_kit.py`, and the record of this page's review of 2026-12-07.

The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the two tags are the ones the kit's own contract carries on this rule, word for word, and the two halves match that row and decision 0006's amendment of 2026-12-07. The kit drops the whole row, so an instance has neither tag until it adds them. Verified: `AGENTS.md`, `drop_rows` in `kit/kit.json`, and `test_the_contract_loses_only_the_rule_on_eval_runs`.
- step: an instance can do what the paragraph asks. The rules table takes more than one tag in a cell, and the `rules` check reads each from its backticks, so the comma inside the second case's name does no harm. Both cases are in a file the kit syncs, and the check compares each tag with the names there. Verified: `register` and `run` in `parts/rules.py`, the cases file and `kit/kit.json`.
- trigger: the condition is unchanged and clear: add the rule back when this workspace proves a page of its own. The **In short** line is unchanged and still true. Verified.
- enforcement: each tag's case shows its half. The first fails an edited playbook until its case is run again. The second edits a module the graded hook imports and expects the finding that names the stamp. "Other than `evals/grade.py`" is kept, as the stamp keeps it. Verified: the second case's expected finding, and `stamp` in `evals/grade.py`.
- placement: the tags stand where the reader is told to add the rule, since the instance's contract no longer holds the row to copy. Verified.
- eval-case: the page is not a playbook or a how-to, and asks no behavior an outcome case would cover. Verified.

Also checked: this page does not say that `--arm` refuses an arm whose files did not change, which the kit's own eval page now does. It gives `--arm` only for "an edit to what one arm alone is given", so an agent following it does not meet the refusal, and the refusal itself names `--rerecord`. Verified: the page and `plan_runs` in `evals/run.py`.
