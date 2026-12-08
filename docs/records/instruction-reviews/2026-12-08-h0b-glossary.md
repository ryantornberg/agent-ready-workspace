---
kind: record
last-reviewed: 2026-12-08
covers: docs/glossary.md
reviewed-at: cd33433, with the uncommitted change of the H0b builder
---

# Instruction review: docs/glossary.md

This records the instruction review of slice H0b's change to the glossary, for its author and the glossary's readers.

**In short:** 1 finding, not blocking: 1 contradiction.

## Scope

In scope: the changed Arm row and the new Batch row. The whole page was read for statements the change makes false. Read beside it: `AGENTS.md`, `INDEX.md`, `evals/README.md` as changed, the kit's seed eval page, `docs/changing-the-machinery.md`, `kit/kit.json`, `evals/run.py`, `evals/batch.py`, `parts/eval_record.py`, and the one-time arm's test in `tests/test_m4_h0b.py`.

The session had no shell. "Verified" below means read in the file named; nothing was run.

Outside the changed rows, noted for the author: the Kit row still says "Planned in slice C8 of M3", though `kit/kit.json` and `wslib/kit.py` are here (verified). The review of 2026-11-23 for slice B6 noted the same.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | The table, the Batch row, against "A batch" and "The wrappers' selection cases" in `evals/README.md` | Not blocking. The row says a batch is every eval run under one yes, "counted over as many calls of `evals/run.py` as it takes". The eval page also calls the wrappers' selection runs batches, each with its own yes and count, and those never go through `run.py`: "Selection runs go through another runner, so their batches are counted by hand". A reader who takes the word from this row would think `run.py` counts a selection batch too, or that a selection run needs no batch. Verified: the row and both sections. Not blocking because the row links the section that says otherwise. Suggested: "Every eval run started under one yes from the maintainer. `evals/run.py` counts its own over as many calls as it takes; a batch of selection runs is counted by hand." | fixed: the row says `run.py` counts its own runs and a batch of selection runs is counted by hand. |

## Checked with no finding

- step: the rows ask for no action. The Batch row's link resolves: the eval page has the heading "A batch", and so does the seed page an instance gets in its place (verified: both pages and `kit/kit.json`; the link check was not run).
- trigger: the purpose and **In short** lines are unchanged and still fit. The new row sits in alphabetical order. Verified.
- enforcement: the rows state no must or never. "A record the gate never reads" is true of a one-time arm: `eval_record` reads `evals/runs/<case>/record.json`, and a one-time arm's record sits deeper, under `one-time/<arm>/` (verified: `run` in `parts/eval_record.py`, `plan_runs` in `evals/run.py`).
- placement: the Batch row defines the word and links the section that owns the rules, without the limit of 150 or what counts. Verified.
- eval-case: the page is a reference page with no proof mark, and asks no new behavior of an agent. Verified.

Also checked, and true: the Arm row was right to drop "recorded once", since `--rerecord` takes a one-time arm and pools its second set of runs with the first. Verified: `plan_runs`, and `test_a_one_time_arm_is_recorded_once_more_beside_its_first_runs`.
