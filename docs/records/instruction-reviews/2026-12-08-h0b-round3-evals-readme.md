---
kind: record
last-reviewed: 2026-12-08
covers: evals/README.md
reviewed-at: 4b8d71d, with the uncommitted change of the m4/h author
---

# Instruction review: evals/README.md

This records the third instruction review of 2026-12-08 of the eval page, for its author and readers of the result.

**In short:** 2 findings, none blocking: 1 step, 1 enforcement. Both are under "The gate", on an unfinished recording and on a short arm.

## Scope

In scope: the page's change since the base commit `cec5308`. The closest reading went to the text that differs from what this page's second record of 2026-12-08 describes: where the operator's own home folder ends, under "What run.py does", and the sentences on an unfinished recording and on `--finish`, under "The gate". The rest of the page was read for statements the change makes false.

Read beside it: `AGENTS.md`, `INDEX.md`, decision 0006, `docs/changing-the-machinery.md`, the `building` and `eval_record` rows of `docs/parts.md`, the README's limits on the eval, the kit's seed eval page, slices H0b and H3 of M4's plan, the defect register, `evals/run.py`, `evals/batch.py`, `evals/grade.py`, `evals/pool.py`, `parts/eval_record.py`, the first 600 lines of `tests/test_m4_h0b.py`, and this page's three earlier records for H0b. The other pages the contract and the index link to were not opened.

The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "The gate", "go on with the first one: repeat its `--arm` or `--rerecord` call with `--resume`", and "Run `python3 evals/grade.py --recorded --stamp`" | Not blocking. The page gives no way on when a graded hook, or a module it imports, changes while one arm's recording is unfinished. `--resume` is then refused, with a message to stamp first. The stamp writes nothing, because the unfinished recording itself counts as a difference: `pending.json` and the new transcripts are not in the record, and a stopped `--arm` has removed old ones that are. The page then reads as "a grade differs", so the case is recorded again, 45 runs. The cheaper way is to put the hook back, finish with `--resume`, and then change the hook and stamp. Neither refusal starts a run or changes a file. Verified: `_standing` and `record_runs` in `evals/run.py`, and `regrade_records` and `stamp` in `evals/grade.py`. Inferred: the whole path, since nothing was run. Suggested: add "Finish an unfinished recording before you change a graded hook: the stamp fails while one is on disk." | fixed: the page says to finish the recording before a graded hook changes. |
| 2 | enforcement | "The gate", "The gate passes no arm that is short of a run" | Not blocking. The sentence is wider than the check. `judge` lets an arm listed under `rerecorded` hold either the runs per arm or twice that, so one that holds only its first runs passes the size test, at the margin of 6. `run.py` can no longer write such a record, since it refuses `--finish` there, so only a record edited by hand gets this far. The defect register holds the line in `judge` as open. Verified: `judge` and `slipped` in `parts/eval_record.py`, and the `--finish` refusal in `record_runs`. Suggested: give the reason as the rule, not as what the gate catches, such as "A record the gate judges needs every run, so `run.py` refuses `--finish` for it"; or have `judge` ask for twice the runs. | fixed: the sentence gives the rule, not what the gate catches. |

## Checked with no finding

- contradiction: the page agrees with the contract's eval rule, decision 0006's amendment of 2026-12-07, the `eval_record` row of `docs/parts.md`, the README's limits and the seed page on which change needs one arm, every arm or the stamp. Verified.
- trigger: the page has no **In short** line, its purpose sentence is unchanged, and the index row "an eval run or batch refused; recording one arm again; re-grading stored runs" leads here. Verified.
- placement: the batch file's and the usage file's forms stay in `evals/batch.py`, and the branch procedure stays on changing the machinery. Verified.
- eval-case: the page is not a playbook or a how-to. `LeakRuleTests`, `OneArmTests` and `FinishTests` in `tests/test_m4_h0b.py` cover the behavior described. Verified: the tests, read, not run.

Also checked, and true:

- **The operator's own home folder.** It becomes `~` before a slash, a colon, the end of the line, a closing quote, or a shell operator such as `;`, a pipe, `&&` or a redirect. `/Users/NAME@corp`, `"/Users/NAME Smith"` and `ls /Users/NAME -l` are refused. A lone `&` or a closing parenthesis after the name is refused too, though a reader may count either as a shell operator; that costs a run and leaks nothing. Verified: `NAME_ENDS`, `QUOTE_ENDS` and `own_home` in `evals/run.py`.
- **A recording started again.** Once a run is kept and nothing changed, `--arm` and `--rerecord` refuse to start again without `--resume`. When the arm's files changed again, `--arm` without `--resume` is accepted after either kind of stop. When they were put back after a stopped `--arm`, both calls are refused, and a recording of every arm is accepted. Verified: `_may_start`, `plan_runs` and `record_runs`, and four tests in `OneArmTests`.
- **`--finish`.** It writes a baseline's or a one-time arm's record, needs no batch and starts no agent. It is refused for a recording of every arm, for `--arm`, and for `--rerecord` of a gated arm. Verified: `record_runs` and `FinishTests`.
- **The command block.** Every flag exists, and each `--count` covers its line's runs: 46 for one probe and 45 runs, 15 for one arm, 20 for a baseline. Verified: `parse` and `plan_runs`.

Already in the defect register, so not counted here: "What changed for this recording" sends the reader to the `run.py` paragraph "above", which is below. M4 slice H1 is to rewrite that section.
