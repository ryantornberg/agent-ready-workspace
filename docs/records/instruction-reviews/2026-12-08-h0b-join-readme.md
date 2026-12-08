---
kind: record
last-reviewed: 2026-12-08
covers: README.md
reviewed-at: 9ad1400, with the uncommitted change of the m4/h author
---

# Instruction review: README.md

This records the instruction review of the README as slice H0b joins it with main, for its author and readers of the result.

**In short:** 2 findings, none blocking: 1 contradiction, 1 enforcement.

## Scope

In scope: the page's change since the base commit `ea5fdb1`. That is the `evals/` row under "What is here", the `eval_record` row under "What is checked, and by what", and two bullets under "Limits", on `eval_record` and on `evals/grade.py`. The rest of the page was read for statements the change makes false, and for text of main's and the branch's that does not fit together.

Read beside it: `AGENTS.md`, `INDEX.md`, `evals/README.md`, `docs/changing-the-machinery.md`, the diff of decision 0006, `docs/records/defects.md` in part, `parts/eval_record.py`, `parts/proof.py` in part, `evals/run.py` in part, `evals/batch.py`, `evals/grade.py`, `workspace.json`, and this page's record of 2026-12-07. The other pages the contract and the index link to were not opened.

The folder holds the branch's commit, not the join, so main's newer files are not in it. `wslib/base_grade.py`, `parts/lifecycle_map.py` and main's CI workflow were looked for in the lines the diff shows as removed; the first and the workflow's change were read there. The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | enforcement | "Limits", the bullet "A change to `evals/grade.py` itself needs its cases recorded again", "so only a record made before then is left out" | Not blocking. The changed sentence says the rule leaves out only a record made before M4. The check leaves out more. A record the base does not hold at all is not held to the rule, and a run recorded on the same branch before `grade.py` changed counts as recorded since the base. So a branch can record a case, change `grade.py` in a later commit and stamp: against the pull request's base, both the stamp and `eval_record` accept it, and CI's base copy leaves those runs to the changed `grade.py`. The bullet names three routes past the rule, and this is not one of them. It matters while a recording and harness work share one pull request, as R3 and this slice do. Verified: `_stamped_at_base`, `_all_new` and `recorded_since_base` in `parts/eval_record.py`, `stamp` and `new_since` in `evals/grade.py`, and `held` in main's `wslib/base_grade.py`. Inferred: the whole path, since nothing was run. Suggested: drop "so only a record made before then is left out", and add the route: "A run recorded on the same branch before the change counts as recorded since the base." | fixed: the bullet names the route. |
| 2 | contradiction | "Proven and unproven pages", the line under the table | Not blocking. The line says "Proven: 1. Unproven: 47." The table above it has 48 unproven rows. No check reads the line: `proof` compares each row with its page and counts nothing. The text is not in this change, so main has the same fault. Verified: a count of the rows, and `run` in `parts/proof.py`. Suggested: write 48, or drop the line. | fixed: 48. |

## Checked with no finding

- step: the changed text gives no command of its own. The run counts are right for three cases at 15 runs per arm: 45 for the guided arm, 135 for every arm. Verified.
- trigger: the page's opening is unchanged, and the changed rows and bullets do not decide when a procedure applies. Verified.
- placement: the rows and bullets sit where the page keeps what is enforced and what is not. Verified.
- eval-case: the change describes checks and asks no new behavior of an agent. Verified.

Also checked, and true:

- **The join.** The text main added stays beside the branch's: the `lifecycle_map` row, the review gate's rows, and the sentences on CI's run of the base's `grade.py`. The last agree with main's workflow, which runs that step before the pull request's own code. Verified: the diff shows none of that text removed from this page.
- **The `eval_record` row.** One arm, or all three, as the row says. Verified: `stale`, `mixed` and `_closed` in `parts/eval_record.py`.
- **The margin.** "A drop of 3 runs or fewer is for a person to read" agrees with `slipped`. Verified.
- **The `evals/` row.** Three of the four cases hold a baseline and no gated record. Verified: the records under `evals/runs/`.

Already in the defect register, so not counted here: "The eval" gives the numbers of M2's closing recording. M4 slice H1 is to replace them.
