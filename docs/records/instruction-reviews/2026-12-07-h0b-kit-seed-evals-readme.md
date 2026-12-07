---
kind: record
last-reviewed: 2026-12-07
covers: kit/seed/evals-README.md
reviewed-at: 1e6785e, with the uncommitted change of the H0b builder
---

# Instruction review: kit/seed/evals-README.md

This records the instruction review of slice H0b's change to the kit's seed eval page, for its author and readers of the result.

**In short:** 4 findings, 2 blocking: 2 step, 1 trigger, 1 contradiction.

## Scope

In scope: the changed **In short** line, the harness and model sentences under "The cases", the new section "A batch", and the rewritten first paragraph of "The gate". The rest of the page was read for statements the change makes false. It was read as an instance gets it, at `evals/README.md`. Read beside it: `AGENTS.md`, `INDEX.md`, `evals/README.md` and decision 0006 as changed, decision 0007, `kit/kit.json`, `wslib/kit.py`, `workspace.json`, `evals/run.py`, `evals/batch.py`, `evals/grade.py`, `parts/eval_record.py` and `tests/test_m4_h0b.py`.

The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "The gate", "`python3 evals/run.py NAME --arm guided`" | Blocking. The command fails as written. Every call that starts an agent needs `--batch`, and without it `run.py` exits 2 with "name the batch this run belongs to". Verified: `Batch.__init__` in `evals/batch.py`, `main` in `evals/run.py`, and `test_every_run_needs_a_batch`. A later edit is also a new yes, so it needs a new batch and its `--count`. Suggested: `python3 evals/run.py NAME --arm guided --batch BATCH --count 15`. `run.py` also refuses `--arm` when the stored arms are from another milestone than the one being built (verified: `_standing`), so an instance that names milestones in `building` then needs every arm. | fixed: the command opens its own batch, and the milestone condition is named. |
| 2 | trigger | The **In short** line | Blocking. It tells a reader to record a case with `--count 45`, and does not say that 45 is a number a person said yes to. That condition is only in "A batch", further down. An agent that acts on the **In short** line alone opens a batch and starts 45 agent runs with no yes, and nothing in `run.py` can tell. Verified: the line, "A batch" and `Batch.__init__`. Marked blocking because a person's yes is skipped, though an agent that reads the whole page would not skip it. Suggested: "once a person has said yes to its 45 runs, record it with ...". | fixed: the line puts the person's yes first. |
| 3 | step | "A batch" | Not blocking. The page does not say how to go on when a batch is full. At the count it gives, 45 for three arms of 15, one failed run leaves the recording unfinished with no room: a failed run counts, and `--resume` in the same batch is refused with "has room for 0". Verified: `record_runs` in `evals/run.py`. The way on is a new yes, a new batch and `--resume`, which the kit's own eval page gives and this page leaves out. The refusal for a full batch, raised as a run starts, names the new batch; the one raised before any run starts does not. | fixed: the page gives the new yes, the new batch and `--resume`, and `run.py`'s refusal names them too, in commit `1dcf352`. |
| 4 | contradiction | "The gate", its last paragraph, "So the kit left one rule out of this workspace's contract" | Not blocking. It describes the rule as "that a change to it, or to the index, needs a new eval run". With this change the contract's row holds a second rule, that a change to grading files alone needs a re-grade that changes no grade, and the kit drops the whole row. Verified: `AGENTS.md`, and `drop_rows` in `kit/kit.json` and `wslib/kit.py`. An instance that adds back what this paragraph describes gets half the rule, and its contract no longer holds the kit's wording to copy. Give the row's text here, or name both halves. | fixed: the paragraph gives both halves of the rule. |

## Checked with no finding

- enforcement: the statements about the hashes, the stamp and the count match `eval_record`, `grade.py` and `batch.py`, which the kit syncs, `batch.py` since this slice. "A person says yes" claims no check. Verified: the code and `kit/kit.json`.
- placement: the section on batches is short, and leaves the usage file's form to the top of `batch.py`. Verified.
- eval-case: the page is not a playbook or how-to, and asks no behavior an outcome case would cover. Verified.

Also checked, and true: an instance made from this kit gets the `model` key, since its manifest is seeded from `workspace.json`; its empty `building` list gives every arm the same milestone, none, so `--arm` works there; and a run writes the grader hash, so the page no longer asks for a stamp after one. Verified: `kit/kit.json`, and `milestone` and `build_record` in `evals/run.py`.
