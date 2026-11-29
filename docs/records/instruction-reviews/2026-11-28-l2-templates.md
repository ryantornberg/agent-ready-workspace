---
kind: record
last-reviewed: 2026-11-28
covers: docs/templates/README.md
reviewed-at: c7f9f3c, with the uncommitted change of the L2 builder
---

# Instruction review: docs/templates/README.md

This records the instruction review of M4 slice L2's change to the templates index, for its author and whoever works down it.

**In short:** 1 finding, none blocking: 1 contradiction.

## Scope

In scope: the uncommitted diff against c7f9f3c to this page, in the table under "Record shapes another page defines". The diff narrows the "Review record" row to a review run by hand. It adds two rows, "Findings record" and "Completion record". The rest of the page was read for how those rows fit it.

Code read at c7f9f3c: `findings_path`, `completion_path`, `findings_text` and `_write` in `wslib/collect.py`, and `slug` in `wslib/dispatch.py`. The argument lists of `review round` and `review collect` in `wslib/runner.py` were also read. Plan: `docs/plans/m4-fail-closed-guards-review-loop-and-evals.md`, section "L2: The completion record" and criteria 35 and 36. Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/review-orchestrator.md` (steps 2, 7, 8 and 10, and "Collecting"), and `docs/records/README.md`.

Run: `python3 ws.py check` exited 0 with the page as the author left it, so its links, including `review-orchestrator.md#collecting`, resolve. Verified.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "Record shapes another page defines", the "Review record" row | Not blocking. The row's last cell says "As step 10 says: the pull request's description, or your report". Step 10 of the review orchestrator still gives three places for a record written by hand. The first is "When the work has a hand-off plan, append it to the plan's 'Results', and commit the plan". The row leaves that one out. A by-hand review of your own work with a plan can still happen. One case is your own pull request in a repository pinned under `src/`. `review round` takes no `--repository`, so step 6 dispatches each session by hand there. Its reader is then sent to the pull request or the report, not the plan. Either the row gains the plan's Results, or step 10 drops that bullet if the case cannot arise. `docs/records/README.md` says the same as this row. Verified: step 10's bullets and the row; the `round` parser in `wslib/runner.py`. Inferred: that a pinned repository's own pull request is reviewed by hand. | fixed: the row names the hand-off plan's Results first, as step 10 does (fa29c83) |

## Checked with no finding

- step: each new row's path matches the code. `docs/records/reviews/findings/<branch>/<tip>.md` and `completions/<branch>/<tip>.json` are `findings_path` and `completion_path`. Both are written through `_write`, which records them in the edit ledger, so "committed on the branch" can be done by name. "Linked from the plan's Results when there is one" is step 10's own branch case. The link to "Collecting" resolves. Verified, read and `ws.py check`.
- trigger: each "Use it when" cell fires on the right event. The by-hand review is "as on someone else's pull request", which is step 7's and step 10's "Otherwise". The findings record is collect on your own branch. The completion record is "the same collect". Neither row asks a person to write a record that the command writes. Verified, read.
- enforcement: the change adds no must or never. Verified, read.
- placement: each row points to "Collecting" or step 10 for the shape and does not restate it, as the page's lead sentence for that table says. The completion record is a JSON file with no page of its own, and "Collecting" defines it, so the row belongs in this table. This settles finding 8 of the review orchestrator's L2 record, which asked for both rows. Verified, read.
- eval-case: a reference page asks no behavior of an agent, and `ws.py check`'s `eval_record` raised nothing for it. Verified.

## Re-check

A fresh session re-checked the fix round on 2026-11-28, at fa29c83, all committed: the page as `git diff c7f9f3c fa29c83` changes it, which is the "Review record" row and the two new rows. It read step 10 of the review orchestrator, `docs/records/README.md` as the same commit changes it, and `findings_path` and `completion_path` in `wslib/collect.py`. It ran `python3 ws.py check`.

| # | Verdict | Evidence |
|---|---|---|
| 1 | Settled. | The row's last cell now reads "the hand-off plan's Results when the work has one, else the pull request's description, or your report". Those are step 10's three places for a record written by hand. `docs/records/README.md` now names the same three. Verified, read. |

What a fix broke: nothing. The "Findings record" and "Completion record" rows still match `findings_path` and `completion_path`, and their links to "Collecting" resolve in `ws.py check`. Verified, read and run.

What the first reading missed: nothing found.
