---
kind: record
last-reviewed: 2026-12-08
covers: evals/README.md
reviewed-at: acec1c8, with the uncommitted change of the m4/h author
---

# Instruction review: evals/README.md

This records the instruction review of the eval page's section on which runs are results, for its author and readers of the result.

**In short:** 2 findings, none blocking: 1 contradiction, 1 enforcement. Both are under "Which runs are results": the count of results that are not recorded, and what happens when the machine has no room.

## Scope

In scope: the page's change since the base commit `ea5fdb1`. The closest reading went to the text that this page's earlier records of 2026-12-08 do not describe: the section "Which runs are results", and the sentences under "What run.py does" that lead to it. The whole page was read.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/changing-the-machinery.md`, the kit's seed eval page, the lines of M4's plan on interrupted runs, the newest rows of the defect register, `evals/run.py`, `evals/batch.py`, `InterruptedRunTests` and `LeftFolderTests` in `tests/test_m4_h0b.py`, the rows on commit `83f7a38` in the branch's findings, and two of this page's earlier records of 2026-12-08, round 3 and interrupted runs. The other pages the contract and the index link to were not opened, and neither were `evals/grade.py`, `evals/pool.py` and `parts/eval_record.py`.

The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | enforcement | "Which runs are results", "When the machine itself has no room, the run is named as not recorded, and the call stops" | Not blocking. This does not hold where the inspection writes most: the two copies of the agent's folder, for the tests on the original code and for the hidden acceptance test. `shutil.copytree` gathers the errors of single files and raises one `shutil.Error`, which is an `OSError` with no `errno`. `_fact` looks for "no room" in `errno` alone, so it takes this for the agent's doing. The fact is recorded as failed, the run is kept and graded, and the call goes on. `--resume` never makes that run again, so a full disk can count against an arm. The output does show the reason. A git call that fails for lack of room is a `RuntimeError`, also with no `errno`: in the inspection its fact is recorded as failed, and before the agent starts the run is not recorded but the call goes on until three in a row. Verified: `_fact`, `_copy`, `inspect` and `one` in `evals/run.py`, and `copytree` in Python 3.9's and 3.15's `shutil.py`. `test_a_machine_out_of_room_is_not_the_agents_doing` raises a plain `OSError` from a stand-in, so it does not cover the copy. Inferred: the whole path, since nothing was run, and how often a disk fills at that moment. Suggested: before R3 freezes `run.py`, have `_copy` or `_fact` tell a copy that ran out of room from one the agent spoiled, with a test. Or narrow the sentence, and tell the reader to look at the reason on each `recorded as failed` line before trusting the record. | fixed on the page, in the commit that adds this record: the sentence is narrowed, and the reader is told to read the reason. The code goes to the [defect register](../defects.md) |
| 2 | contradiction | "Which runs are results", "Two kinds of result are still not recorded" | Not blocking. The section itself names two more. A run whose agent had finished is a result by the table's first row, yet it is not recorded when Ctrl-C comes before it is written, or when the machine has no room. The second of the two kinds is also named too narrowly: "a transcript that would identify you" leaves out another account's home folder and the machine's temporary folder, which "What run.py does" says are refused too, and forms such as `cd /home/user && ls`, which identify nobody. A reader who meets such a refusal does not find it here. The section does not say what follows for either kind; both count toward the batch, and `--resume` makes them again. Verified: the table and both paragraphs on the page, and `leaks`, `run_once` and `one` in `evals/run.py`. Suggested: "Two more kinds of result are not recorded: a run on another model, and a transcript that `run.py` refuses to write, as "What run.py does" says. Each counts toward the batch, and `--resume` makes it again.", with a link to that section. | fixed in the commit that adds this record, as suggested |

## Checked with no finding

- step: `--resume` exists and makes only the missing runs. The way on when the batch has too little room is under "A batch", with both calls. The link to the new section resolves to its heading. Verified: `parse` and `record_runs` in `evals/run.py`, and the page.
- trigger: the page has no **In short** line, its purpose sentence is unchanged, and the index row "an eval run or batch refused" leads here. The new heading says what the section decides. Verified.
- placement: the rule on results has one home on the page, and "What run.py does" links to it instead of restating it. Nothing restates procedure endings. Verified.
- eval-case: the page is not a playbook or a how-to, and carries no proof mark. `InterruptedRunTests` and `LeftFolderTests` cover the behavior described, apart from finding 1's case. Verified: the tests, read, not run.

Also checked, and true:

- **One function decides.** `run_once` asks `not_a_result` alone, with the log and the exit code, which is None when the time was up. It reads no grade and no state line. Verified.
- **A result.** A refusal, a full context and an answer past the length limit are kept. So is a run out of time after a turn, unless its log ends on a limit or an outage. An outage that passed does not count against a run. Verified: `not_a_result` and `test_a_result`.
- **Not a result.** No turn by the agent itself, a limit, an outage or an execution error at the end, with or without a hang, and a kill. An agent killed after its closing result had finished, so its run is a result; the table's two rows can be read that way. Verified: `not_a_result` and `test_not_a_result`.
- **Ctrl-C.** A finished run not yet written is named, counts, and is made again. The processes that inspect a folder run in a session of their own, so Ctrl-C does not reach them and pass for a failed fact. Verified: `sh`, `one` and the pool in `record_runs`, and two tests.
- **A folder that cannot be read in part.** With `README.md` removed by the commit, one fact is recorded as failed and the others stand. The quoted output is the text `_fact` prints. Verified: `_fact`, `inspect` and `LeftFolderTests`.
- **Another agent tool.** `not_a_result` is in the list of functions to replace, on the page and in the docstring of `run.py`. Verified.

Already in the defect register, so not counted here: "above" in "What changed for this recording", the stamp beside an unfinished recording, and the short model name in the selection command. The register's first open row, on git failing in `inspect`, is out of date: the code at `acec1c8` does what the row proposes, and the page no longer says to report such a run before `--resume`, as the row claims it does. Verified.
