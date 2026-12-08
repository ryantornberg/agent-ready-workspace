---
kind: record
last-reviewed: 2026-12-08
covers: evals/README.md
reviewed-at: 9ad1400, with the uncommitted change of the m4/h author
---

# Instruction review: evals/README.md

This records the instruction review of the eval page as slice H0b joins it with main, for its author and readers of the result.

**In short:** 2 findings, none blocking: 1 step, 1 trigger. The second is cheapest to fix before R3 is recorded.

## Scope

In scope: the page's change since the base commit `ea5fdb1`. The closest reading went to "The gate", where main's paragraph on the base commit's `grade.py` now stands among the branch's on the hashes, the stamp and one arm's recording. The whole page was read.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/changing-the-machinery.md`, the `building` and `eval_record` rows of `docs/parts.md`, the README's limits on the eval, the diff of decision 0006, the newest rows of the defect register, `evals/run.py` in part, `evals/batch.py`, `evals/grade.py`, `evals/pool.py`, `parts/eval_record.py`, and this page's round 3 record of 2026-12-08. The other pages the contract and the index link to were not opened.

The folder holds the branch's commit, not the join, so main's `wslib/base_grade.py` and its CI workflow were read in the lines the diff shows as removed. The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | trigger | "The gate", the paragraph on the base's copy of `grade.py`, against the index's chain "Change the eval harness or a grader" | Not blocking. The join brings in `wslib/base_grade.py`, which calls the base copy's `regrade_records` and reads its lines by their form. A change to that call or form in `grade.py` can break CI's step on a later pull request. The index's chain for a grader change names `wslib/shell.py` and `parts/eval_record.py`, and not this file. So `chain_reminder` does not show it to an agent that edits `grade.py`. `INDEX.md` is given to the guided arm: after R3, adding the path costs new runs of that arm, 45 of them, and before R3 it costs none. Verified: the chain in `INDEX.md`, and `LINE`, `RUN_LINE` and `judge` in main's `wslib/base_grade.py`. Suggested: add `wslib/base_grade.py` to the chain in the join, before R3, with the index's own review. | deferred to the [defect register](../defects.md), queued for slice Z: it edits `INDEX.md` for other reasons, and R4 then records the guided arm anyway. |
| 2 | step | "The wrappers' selection cases", "on the small model the recordings use", and the command's `--model haiku` | Not blocking. Since this change, the recordings run on the full id the manifest's `eval_record` entry names, `claude-haiku-5-5`, and `run.py` takes no model of its own. The selection command still names a model by the short name `haiku`. The two can part when the short name moves to a newer model, or when the manifest's id changes. The selection runs would then not be on the model the sentence asks for, and nothing would say so. Verified: the sentence, the command, `workspace.json`, and `parse` and `eval_model` in `evals/run.py`. Inferred: that the short name can come to mean another model, and that `claude plugin eval` takes a full id. Suggested: give the command the manifest's id, with a word on where it comes from, after one check that the command accepts it. | deferred to the [defect register](../defects.md): whether the command takes a full id needs a `claude plugin eval` run, and H0b starts none. |

## Checked with no finding

- contradiction: the page agrees with the contract's eval rule, decision 0006's amendment of 2026-12-07, the machinery page's trap and the `eval_record` row of the parts page, on which change needs one arm, every arm or the stamp. Verified.
- enforcement: the page gives the condition on a change to `grade.py` in full: a record is refused "unless every run in it was recorded since the base". The README and the machinery page state it wider; their records of this review say so. Verified: `_not_stamped_after_a_grader_change` in `parts/eval_record.py` and `stamp` in `evals/grade.py`.
- placement: the batch file's and the usage file's forms stay in `evals/batch.py`, and the branch procedure stays on the machinery page. Verified.
- eval-case: the page is not a playbook or a how-to, and carries no proof mark. Verified.

Also checked, and true:

- **Main's paragraph in the join.** CI's base step judges the runs the base holds by content, under any name or folder, and runs before the pull request's own code. The stamp and the re-grade step find new runs by path. Verified: `held` and `judged` in `wslib/base_grade.py`, main's workflow, and `new_since` in `evals/grade.py`.
- **The command block.** Every flag exists, and each `--count` covers its line's runs. Verified: `parse` and `plan_runs`.
- **A batch.** 150 runs at most, a count that cannot be raised, and a new batch for more runs. Verified: `Batch` in `evals/batch.py`.
- **What `pool.py` prints.** The pooled table, what made the runs, and the one-time arms. It does not print the table of runs passing each grader, which "prints the tables above" could be read to include. That is too small to count. Verified: `tables`.

Already in the defect register, so not counted here: "above" in "What changed for this recording", and the sentence that the stamp fails while an unfinished recording is on disk. M4 slice H1 is to edit both.
