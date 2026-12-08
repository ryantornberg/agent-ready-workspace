---
kind: record
last-reviewed: 2026-12-08
covers: evals/README.md
reviewed-at: cd33433, with the uncommitted change of the H0b builder
---

# Instruction review: evals/README.md

This records the instruction review of slice H0b's later change to the eval page, for its author and readers of the result.

**In short:** 1 finding, not blocking: 1 enforcement.

## Scope

In scope: the two changed passages. One is under "What run.py does", on how a path's `folder/..` is resolved before the leak rule looks. The other is under "The gate", on the arm `--arm` refuses. The rest of the page was read for statements the change makes false. Read beside it: `AGENTS.md`, `INDEX.md`, decision 0006, `docs/changing-the-machinery.md`, the `eval_record` row of `docs/parts.md`, the README's limits on the eval, the kit's seed eval page, `evals/run.py`, `evals/batch.py`, `evals/grade.py`, `parts/eval_record.py`, the leak rule's and the one-arm tests in `tests/test_m4_h0b.py`, and the record of this page's review of 2026-12-07.

The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | enforcement | "The gate", "a missed margin is recorded once more with `--rerecord` and pooled, never replaced" | Not blocking. The "never" is wider than the refusal it is joined to. `--arm` does refuse an arm whose files did not change. A call with neither `--arm` nor `--rerecord` refuses nothing of the kind: it plans every arm without reading the stored record, deletes the stored runs and writes a new record in their place. So after a missed margin, `python3 evals/run.py CASE --batch NAME --count 45` replaces the runs that missed. `eval_record` compares the new record with the base commit's, so it does not see a missed one that was never committed. Verified: the last line of `plan_runs` and the `plan.kept is None` branch of `record_runs` in `evals/run.py`, and `_held_to_its_past` in `parts/eval_record.py`. The batch file still shows the extra runs. Suggested: keep the rule, and add that `run.py` does not refuse a recording of every arm made for that reason, so that part rests on the agent's word, as "A batch" says of the yes. | fixed: the page says `run.py` does not refuse a recording of every arm made to replace a miss, and that this rests on the agent's word. |

## Checked with no finding

- contradiction: `--arm` refuses an arm whose hash is the stored one, and its message names `--rerecord`, as the page says (verified: `plan_runs`, and `test_an_arm_whose_files_did_not_change_is_not_replaced`). `eval_record` asks for `--arm` only when that arm's hash differs, so it never sends an agent to a call this rule refuses for that reason (verified: `stale` and `run`). The command block's comments on `--arm` and `--rerecord`, and decision 0006's "recorded once more, and the two are judged pooled", agree. Each `folder/..` is resolved one at a time, the leftmost first, and the text is read at every step (verified: `_readings` and `home_folders`). "A folder that a path enters and leaves again" was read as a home folder, the paragraph's subject: `/home/user/../bob/../user/x` is refused and `/home/user/a/../b` passes (verified: both are in `LeakRuleTests`).
- step: the change adds no command. `--rerecord` exists, and the block under "Run it yourself" gives its batch and count. Verified.
- trigger: the page has no **In short** line, its purpose sentence is unchanged, and the index row "recording one arm again" still leads here. Verified.
- placement: the refusal sits beside the description of `--arm`, and the leak rule's detail stays in the paragraph that holds the rest of it. Verified.
- eval-case: the page is not a playbook or a how-to. Tests cover both changed behaviors. Verified: the tests, read, not run.
