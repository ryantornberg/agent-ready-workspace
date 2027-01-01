---
kind: record
last-reviewed: 2026-12-08
covers: docs/orchestration.md
reviewed-at: 9ad1400, with the uncommitted change of the m4/h author
---

# Instruction review: docs/orchestration.md

This records the instruction review of the orchestration page as slice H0b joins it with main, for its author and readers of the result.

**In short:** no findings: 0 in each of the six classes.

## Scope

In scope: the page's change since the base commit `ea5fdb1`, in "The binding": where a tier's model is set, and where the evals' model is set. The whole page was read, for text of main's and the branch's that does not fit together.

Read beside it: `AGENTS.md`, `INDEX.md`, `evals/README.md`, the diff of decision 0014, the `tiers` and `eval_record` entries of `workspace.json`, `eval_model` in `evals/run.py`, `mixed` in `parts/eval_record.py`, and this page's record of 2026-12-07. The other pages the contract and the index link to were not opened.

The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: "The binding" agrees with decision 0014's amendment of 2026-12-07 and with the eval page: the harness runs the model the manifest's `eval_record` entry names, and the tier binding stays the only place a tier's model is set. Verified.
- step: the entry the page names exists and holds a full id, so "Read the current values there" can be followed. Verified: `workspace.json`.
- trigger: the purpose and **In short** lines are unchanged and still fit. Verified.
- enforcement: "a new one there means every case is recorded again" holds for the gated records, since `mixed` asks for every arm when a record's runs name another model than the manifest's. Verified.
- placement: two short facts keep the sentence before them true, and the detail stays on the eval page. Verified.
- eval-case: the page is marked unproven with `prove-by: M4`. Verified.

Noted for the author, outside this page: the wrappers' selection runs are evals too, and their command names a model by its short name, not by the manifest's id. The eval page's record of this review has that as a finding.
