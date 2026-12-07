---
kind: record
last-reviewed: 2026-12-07
covers: docs/decisions/0006-what-proven-means.md
reviewed-at: 1e6785e, with the uncommitted change of the H0b builder
---

# Instruction review: docs/decisions/0006-what-proven-means.md

This records the instruction review of slice H0b's amendment to decision 0006, for its author and readers of the result.

**In short:** 5 findings, 2 blocking: 2 step, 2 contradiction, 1 enforcement.

## Scope

In scope: the new amendment of 2026-12-07 and its six bullets, the words added to the amendment of 2026-11-21, the sentence removed from H0a's amendment, and the two new rows of the rules table. The whole record was read for statements the change makes false. Read beside it: `AGENTS.md`, `INDEX.md` and `evals/README.md` as changed, `docs/layout.md`, `docs/templates/decision-record.md`, decision 0007, M4's plan, `kit/kit.json`, `parts/links.py`, `parts/proof.py`, `parts/eval_record.py`, the names of both proof checks' cases, `evals/run.py`, `evals/batch.py`, `tests/test_kit.py` and `tests/test_m4_h0b.py`.

The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "Decision", the amendment of 2026-12-07, its link to M4's plan | Blocking. The link leads to nothing in an instance. The kit syncs this record and never syncs `docs/plans/`, so the target is missing there, and the `links` check fails a link to a missing file, with no exemption for this one. Verified: `kit/kit.json`, `parts/links.py` and the `links` entry of `workspace.json`. No other decision record, playbook, template or synced page at the top of `docs/` links into `docs/plans/` (verified by a search). So `python3 ws.py check` would fail in every new instance, and so would `test_selftest_and_check_pass_in_the_instance`, which expects exit 0 (inferred: neither was run). Name the plan without a link; H0a's amendment cites its answers with none. | fixed: the plan is named with no link. |
| 2 | step | "Decision", the amendment of 2026-11-21, `python3 evals/run.py <case> --baseline --attempt M<n>` | Blocking. The change adds the new path to this sentence and leaves the command, which now fails: `run.py` exits 2 for any call that starts an agent without `--batch`, and a new batch needs `--count`. Verified: `Batch.__init__` in `evals/batch.py`, and `test_every_run_needs_a_batch`. `--attempt` still works, as another name for `--milestone` (verified: `parse`). This is the command the record gives for making a failed proof attempt. Say in the new amendment that since H0b the call also names its batch, with a link to the eval page. | fixed: the new amendment says the command also takes `--batch` and `--count`, with a link to the eval page. |
| 3 | contradiction | "Decision", the amendment of 2026-12-07, "on the maintainer's answers to Q6, Q51, Q92 and Q140 in M4's plan" | Not blocking. The plan holds no Q140: a search of `docs/` finds it only in this sentence. Of the others, only Q6 settles something the bullets say. Q51 is about debugging's cases and Q92 about the leak rule, and no bullet mentions either. The answers the plan does hold for these bullets are "One arm is re-recorded alone", of 2026-11-26, for the split hash, and Q108 for the two-arm baseline. Verified: the plan's settled decisions. A reader who checks who approved the split finds nothing under the numbers given. If Q140 is a later answer, record it in the plan. | fixed: the amendment cites the decision of 2026-11-26, Q6 and Q108. |
| 4 | contradiction | "Decision", the end of H0a's amendment, against `docs/templates/decision-record.md` and `docs/layout.md` | Not blocking. An accepted record "changes only by an amendment". The change deletes H0a's last sentence, "Until H0b rewrites the contract's eval rule, read that rule as covering what an agent is given", and no amendment says so. The words added to the amendment of 2026-11-21 are labelled with their slice, and the plan asks for them; the deletion has neither. Verified: the change, both rules and the plan's H0b item 10. Put the sentence back and let the last bullet say it no longer holds, as the third bullet does for the stamp. | fixed: the sentence is back, and the last bullet says it no longer holds. |
| 5 | enforcement | "Rules", the table | Not blocking. The fifth bullet widens a gate: `eval_record` gates a page marked proven anywhere under `docs/`. The table gives a row to the bullet's other half, on proof keys, and none to this one. Cases that show it exist: `a page marked proven outside the playbooks folder needs a case too` and `so does a section marked proven there`. Verified: `parts/eval_record.cases.json`. | fixed: the table has a row for it, with both cases. |

## Checked with no finding

- trigger: the **In short** line sums up the marks and the gate, which the amendment leaves as they were, so it needs no edit. Verified.
- placement: the amendment is dated and follows the last one, and the steps stay on the eval page. Verified.
- eval-case: a decision record asks no behavior an outcome case would cover. Verified.

Also checked, and true: the five tags of the two new rows name cases that exist; the split hash, the model and milestone rules and the version warning match `shared_files`, `arm_files`, `mixed` and `run` in `parts/eval_record.py`; `run.py` writes the grader hash; the baseline's path and its three keys match `plan_runs`; and `proof` fails a proof key on a page of another kind. Verified: the code and the case names. The contract does not label `grade.py` as the exception the last bullet names; that finding is in the contract's own record.
