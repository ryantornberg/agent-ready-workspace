---
kind: record
last-reviewed: 2026-12-08
covers: evals/README.md
reviewed-at: 99f929c, with the uncommitted change of the m4/h author
---

# Instruction review: evals/README.md

This records the instruction review of the eval page's text on runs cut short, for its author and readers of the result.

**In short:** 2 findings, 1 of them blocking: 1 step, 1 enforcement. The blocking one is the way on after three lost runs, which `run.py` refuses when the batch has no room to spare.

## Scope

In scope: the page's change since the base commit `ea5fdb1`. The closest reading went to the text that this page's earlier records of 2026-12-08 do not describe: the stop after three runs in a row, under "A batch", and which runs are kept, under "What run.py does". The whole page was read.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/changing-the-machinery.md`, the README's eval section and limits, the kit's seed eval page, slice H0b and the newest changes in M4's plan, the newest rows of the defect register, `evals/run.py`, `evals/batch.py`, `tests/test_m4_h0b.py` in part, and this page's four earlier records of 2026-12-08. The other pages the contract and the index link to were not opened, and neither were `evals/grade.py`, `evals/pool.py` and `parts/eval_record.py`.

The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "A batch", "Find the cause, then repeat the call with `--resume` and without `--count`" | Blocking. The command fails when the batch was opened with only as many runs as the recording needs, as every recording in the page's command block is. Each lost run counts, so after three the batch has room for at least three fewer runs than are missing. `run.py` then starts nothing and exits 2. With the block's batch of 46, one probe, R runs kept and three lost leave room for 42 - R, and 45 - R are missing. The sentence on going on in the next batch does not cover this: it speaks of a full batch, and this one still has room. A new batch also needs `--count`, which the step says to leave out. The refusal starts no run, changes no file and names the way on: a new yes and a new batch. Verified: the comparison of `need` with `room` in `record_runs`, and `room` and `__init__` in `Batch`. The tests that resume in the same batch open it with room to spare. Inferred: the whole path, since nothing was run. Suggested: "Find the cause. If the batch still has room for every missing run, repeat the call with `--resume` and without `--count`. If not, ask for a new yes to the missing runs, and repeat it with `--resume` in a new batch, with that batch's `--count`." | fixed in the commit that adds this record: the page gives both ways on, and the message of `run.py` points to it |
| 2 | enforcement | "What run.py does", "So a run that the agent finished, however badly, is kept and graded" | Not blocking. One kind of bad finish is not kept. When a git call fails while `run.py` inspects the folder the agent left, the run is reported as not recorded, and `--resume` makes it again. An agent that commits the removal of `README.md` causes this, since `inspect` reads `HEAD:README.md` with a call that raises on failure; so does one that breaks the folder's repository. Such a run would probably have failed a grader, so dropping it can raise its arm's pass rate. The docstring of `run.py` makes the same claim. Verified: `inspect`, `git` and `sh`, and the `RuntimeError` branch of `one` in `record_runs`; the tests of `InterruptedRunTests` replace `inspect` with a stand-in, so none covers it. Inferred: the whole path, and how often an agent would do this. Suggested: have `inspect` record such a folder as failed state lines, before R3 freezes `run.py`; or name the exception here, and have the agent report a run lost this way before it resumes. | fixed on the page, in the commit that adds this record: it names the exception and what to do. The code is the same on main and outside the two faults this change may fix, so it goes to the [defect register](../defects.md). Verified by its author: `inspect` raises on a folder whose commit removes `README.md` |

## Checked with no finding

- contradiction: the added text agrees with the contract, the machinery page's batch rule and trap, the seed page's batch section and M4's plan, by which a person or a session resumes after a usage limit and nothing restarts on its own. Verified.
- trigger: the page has no **In short** line, its purpose sentence is unchanged, and the index row "an eval run or batch refused" leads here. Verified.
- placement: the stop sits with the count it protects, and the rule on which runs are kept sits with the rest of what `run.py` does. Neither restates procedure endings. Verified.
- eval-case: the page is not a playbook or a how-to, and carries no proof mark. `InterruptedRunTests` covers the added behavior, apart from finding 2's case. Verified: the tests, read, not run.

Also checked, and true:

- **Three in a row.** Runs are counted in the order they end, and a recorded run starts the count again. A refused transcript counts, and a run that was never started does not. Runs under way end, count, and are kept when they finish. Verified: `failed` and `one` in `record_runs`, and six tests in `InterruptedRunTests`.
- **What is cut short.** A missing closing result, an interrupted turn, a usage limit and an outage leave no transcript. A refusal, a full context, an answer past the length limit and a run out of time are kept. Verified: `cut_short` and `run_once`.
- **What `run.py` reads to decide.** Beside the closing result and the exit code, `cut_short` reads the error on the agent's last turn and whether the agent had used a tool. The page leaves both out. Neither is a measure of how well the agent did, so this is too small to count. Verified: `cut_short`.
- **Another agent tool.** `cut_short` belongs in the list of functions to replace, since it reads Claude Code's own fields. Verified: `cut_short` and the docstring of `run.py`.
- **The command block.** Every `run.py` flag exists, and each `--count` covers its line's runs when none is lost. Verified: `parse` and `plan_runs`.

Already in the defect register, so not counted here: "above" in "What changed for this recording", the stamp beside an unfinished recording, and the short model name in the selection command. Two more of its rows, on a run that stops partway and on an outage that uses up the count, still read as open, though the code at `99f929c` does what each proposes.
