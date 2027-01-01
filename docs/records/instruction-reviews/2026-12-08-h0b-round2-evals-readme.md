---
kind: record
last-reviewed: 2026-12-08
covers: evals/README.md
reviewed-at: 206b532, with the uncommitted change of the m4/h author
---

# Instruction review: evals/README.md

This records the second instruction review of 2026-12-08 of the eval page, for its author and readers of the result.

**In short:** 4 findings, none blocking: 1 contradiction, 2 step, 1 enforcement. All four are about the two sentences on unfinished and short arms under "The gate".

## Scope

In scope: the three changed passages. They are the red team graders' paragraph under "The proof attempts", the leak rule's normalizing under "What run.py does", and three added sentences under "The gate": on runs recorded before a milestone was named, on an arm's unfinished recording, and on an arm `--finish` left short. The rest of the page was read for statements the change makes false.

Read beside it: `AGENTS.md`, `INDEX.md`, decision 0006, `docs/changing-the-machinery.md`, the `eval_record` row of `docs/parts.md`, the kit's seed eval page, `evals/run.py`, `evals/batch.py`, `parts/eval_record.py`, both red team hidden tests, the case `red-team-fail-closed`, `tests/test_m4_h0b.py`, and this page's earlier record of 2026-12-08. Of `parts/eval_record.cases.json`, only the case names and parts of the milestone cases were read.

The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "The gate", "An arm that `--finish` left short never passes, and needs every arm recorded again" | Not blocking. The second half is too wide, and disagrees with the table above it. When what the short arm is given has changed since its runs, `--arm` is allowed and replaces them with a full set, and `eval_record` asks for that arm alone. An agent following the sentence would ask for 45 runs where 15 do. Verified: `_may_start` in `evals/run.py` refuses a short arm only when `stands` is true, and the `changed` branch of `run` in `parts/eval_record.py` does not read the arm's size. Suggested: "needs every arm recorded again, unless what it is given has changed since". | fixed: the sentence holds only while the arm's files are unchanged. |
| 2 | enforcement | "The gate", the same sentence, "never passes" | Not blocking. One short arm does pass. When a `--rerecord` was started and none of its runs was recorded, as in an outage, `--rerecord guided --finish` writes a record that lists the arm under `rerecorded` and holds only its first runs. `judge` allows such an arm either the runs per arm or twice that, so its size passes. The margin then widens from 3 to 6 with no new run behind it, so a guided arm that missed by a few runs can pass. Verified: `plan_runs`, `finished_record` and `build_record` in `evals/run.py`; `judge` and `slipped` in `parts/eval_record.py`. Inferred: the whole path, since nothing was run. Suggested: have `judge` require twice the runs of an arm listed under `rerecorded`, which makes the sentence true; or name the exception here. | fixed on the page, which now claims only that an arm left short of its runs per arm fails. The size `judge` allows is the same on main, so it is deferred to the [defect register](../defects.md). |
| 3 | step | "The gate", "so go on with the first one, with `--resume`" | Not blocking. The instruction has no branch for when `--resume` is refused. It is refused when the arm's files changed again after the recording started; the way on is then the same call without `--resume`. If the files were put back as they were, the old runs are gone and every arm is needed. The sentence also does not say to repeat `--arm ARM` or `--rerecord ARM`: `--resume` without it is read as a recording of every arm, and is refused. Each refusal starts no run and changes no file, and the refusal that sends an agent here prints the call to make, so the cost is small. Verified: the comparison with `basis` in `record_runs`, and `_may_start`, in `evals/run.py`. Suggested: "go on with the first one, with the same `--arm` or `--rerecord` and `--resume`; leave `--resume` out if its files changed again". | fixed: the sentence says which call to repeat, and when to leave `--resume` out. |
| 4 | step | "The gate", "An arm that `--finish` left short" | Not blocking. `--finish` is named here and nowhere else on the page, so a reader cannot tell what it does or when to use it. It writes the record from the runs on disk when the missing ones cannot be repeated. Since a gated record finished short does not pass, apart from finding 2's case, a reader should know that before using it, not after. Verified: the page, searched, and the docstring and help text of `evals/run.py`. Suggested: say in a clause what `--finish` does, and that `--resume` is the way to a record that can pass. | fixed: the page says what `--finish` does, and to use `--resume` for a record that must pass. |

## Checked with no finding

- trigger: the page has no **In short** line, its purpose sentence is unchanged, and the index row "an eval run or batch refused; recording one arm again" still leads here for the new refusals. Verified.
- placement: each added sentence sits beside the rule it extends, and none restates procedure endings. Verified.
- eval-case: the page is not a playbook or a how-to. `tests/test_m4_h0b.py` covers the refusal of a second arm, the resumed arm, the short arm and the leak rule's new forms. Verified: the tests, read, not run.

Also checked, and true:

- **The red team graders.** The hidden tests accept the plan's Red team table when it is settled whole, and only otherwise read the records' Disposition columns. They check no other heading or column of a record. Verified: `test_the_plan_is_red_teamed_and_every_finding_settled` and `unsettled` in both hidden tests.
- **The leak rule.** `~`, `$HOME` and `${HOME}` before a slash become `/home/user` after the separators are normalized and before quotes are dropped and `..` is resolved, the order the page gives. `~/../NAME` is then read as another account's folder. Verified: `HOME_ITSELF`, `home_folders` and `_readings` in `evals/run.py`, and `LeakRuleTests`.
- **Runs from before a milestone was named.** Once the manifest names one, `eval_record` asks for every arm after an edit to one arm's files, and `run.py` refuses `--arm` and `--rerecord`. Verified: `_closed` in `parts/eval_record.py` and `_standing` in `evals/run.py`.
- **A second arm is refused.** While one arm's recording is unfinished, both `--arm` and `--rerecord` refuse another gated arm. Verified: `_may_start`, and `test_a_second_arm_waits_until_the_first_ones_stopped_recording_is_finished`.
