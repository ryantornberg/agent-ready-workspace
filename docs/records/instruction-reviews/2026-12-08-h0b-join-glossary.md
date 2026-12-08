---
kind: record
last-reviewed: 2026-12-08
covers: docs/glossary.md
reviewed-at: 9ad1400, with the uncommitted change of the m4/h author
---

# Instruction review: docs/glossary.md

This records the instruction review of the glossary as slice H0b joins it with main, for its author and the glossary's readers.

**In short:** no findings: 0 in each of the six classes.

## Scope

In scope: the page's change since the base commit `ea5fdb1`, which is the changed Arm row and the new Batch row. The whole page was read, for text of main's and the branch's that does not fit together.

Read beside it: `AGENTS.md`, `INDEX.md`, `evals/README.md`, `docs/playbooks/red-team-review.md`, `evals/run.py` in part, `evals/batch.py`, `parts/eval_record.py`, and this page's record of 2026-12-08 for H0b. The other pages the contract and the index link to were not opened.

The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the Batch row agrees with "A batch" and "The wrappers' selection cases" on the eval page: `run.py` counts its own runs, and a batch of selection runs is counted by hand. The Arm row agrees with `--rerecord`, which takes a one-time arm. Verified: both sections, and `plan_runs` in `evals/run.py`.
- step: the rows ask for no action, and the Batch row's link names a heading the eval page has. Verified by reading; the `links` check was not run.
- trigger: the purpose and **In short** lines are unchanged and still fit, and the new row sits in alphabetical order. Verified.
- enforcement: the rows state no must. "A record the gate never reads" is true of a one-time arm, whose record sits under `one-time/<arm>/`, while `eval_record` reads `evals/runs/<case>/record.json`. Verified: `run` in `parts/eval_record.py`.
- placement: the Batch row defines the word and links the section that owns the rules. Verified.
- eval-case: the page is a reference page with no proof mark, and asks no new behavior of an agent. Verified.

Noted for the author, outside this page: the defect register's open row on the glossary's Kit row no longer holds once this page is committed. The row here describes the kit as built, and no longer says it is planned. Verified: both rows.
