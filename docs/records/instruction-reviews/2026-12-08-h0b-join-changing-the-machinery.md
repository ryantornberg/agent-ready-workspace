---
kind: record
last-reviewed: 2026-12-08
covers: docs/changing-the-machinery.md
reviewed-at: 9ad1400, with the uncommitted change of the m4/h author
---

# Instruction review: docs/changing-the-machinery.md

This records the instruction review of the machinery page as slice H0b joins it with main, for its author and readers of the result.

**In short:** 1 finding, not blocking: 1 enforcement.

## Scope

In scope: the page's change since the base commit `ea5fdb1`. It adds the batch count to the eval row of "What counts as machinery", extends the rule on a change the eval covers, adds a rule on batches, and rewrites the trap on a change the eval covers. The whole page was read, for text of main's and the branch's that does not fit together.

Read beside it: `AGENTS.md`, `INDEX.md`, `evals/README.md`, the README's limits on the eval, the diff of decision 0006, `parts/eval_record.py` and the names of the cases the rules tag, `evals/run.py` in part, `evals/batch.py`, `evals/grade.py`, `workspace.json`, and this page's record of 2026-12-07. The other pages the contract and the index link to were not opened.

The folder holds the branch's commit, not the join, so main's change to CI was read in the lines the diff shows as removed. The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | enforcement | "Rules", the row on a change to a hook a grader runs, "CI's check against the pull request's base holds that" | Not blocking. The row says a change to `evals/grade.py` is not stamped onto runs graded before it, and that CI's check against the base holds that. It holds it only for runs the base has. Runs recorded on the same branch before the change count as recorded since the base, so CI accepts a stamp on them. The row's tag shows the narrower rule: "not stamped onto runs the base holds unchanged". The trap's own advice, to record every gated case again, is right, so an agent that follows it is not misled. The sentence is not in this change. Verified: `_all_new` and `recorded_since_base` in `parts/eval_record.py`, `stamp` in `evals/grade.py`. Inferred: what CI would print, since nothing was run. Suggested: "CI's check against the pull request's base holds that for the runs the base has; for runs recorded on the branch before the change, it rests on the agent's word." The README's record of this review has the same gap, in its Limits. | fixed: the rule says what rests on the agent's word. |

## Checked with no finding

- contradiction: the trap and the rules agree with the contract's eval rule, the eval page's "The gate" and "A batch", and decision 0006's amendment of 2026-12-07. The trap's "open no pull request until the commit with the records passes every hook" fits main's step 5, where the branch is pushed and reviewed before the pull request opens. Verified.
- step: `--batch NAME --count N`, the stamp, `check --staged`, `check --message FILE` and `check --commits` are each given with what they need, and the trap asks for the maintainer's yes before a batch is opened. Verified for the flags of `run.py` and `grade.py`, in `parse` and `main`. Inferred for the three `ws.py check` forms, which this change leaves as they were.
- trigger: the purpose and **In short** lines are unchanged and still fit. Verified.
- placement: the trap links the eval page for the detail, and the batch's rules stay there. Verified.
- eval-case: the page is marked unproven with `prove-by: M4`. Verified.

Also checked, and true:

- **The extended rule's tags.** All three cases exist in `parts/eval_record.cases.json`. Verified.
- **The batch rule.** `run.py` refuses a call that names no batch, and a run past the count. Helpers can still pass the count, as the row says. Verified: `Batch.__init__`, `start` and `report` in `evals/batch.py`.
- **The join.** Main's steps 5 and 6, and its rules on `ws.py ready` and `ws.py merge`, are kept whole. Verified: the diff removes none of them.
