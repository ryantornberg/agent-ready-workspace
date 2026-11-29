---
kind: record
last-reviewed: 2026-11-28
covers: docs/playbooks/architecture-review.md
reviewed-at: 0426275, with the uncommitted change of the L1 builder
---

# Instruction review: docs/playbooks/architecture-review.md

This records the instruction review of M4 slice L1's change to the architecture review playbook, for its author and whoever works down it.

**In short:** 3 findings, 1 blocking: 3 step.

## Scope

In scope: the staged diff against 0426275 to this page: the "When it runs" bullet on the orchestrator's round, step 3, which now dispatches with `python3 ws.py dispatch architecture-review`, step 4's sentence for a dispatched reviewer, step 5's retry, and "The template". The rest of the page was read for how the new text fits it, in particular step 9, the big-picture pass and "The reply".

Read beside it, as staged: `AGENTS.md`; `INDEX.md`; `docs/playbooks/review-orchestrator.md`, steps 6 and 7 and "The round"; `docs/orchestration.md`. Sources: the plan `docs/plans/m4-fail-closed-guards-review-loop-and-evals.md`, section "### L1: Dispatch" and criteria 32 to 34. Code read as staged: `wslib/dispatch.py`, the `dispatch` parser in `wslib/runner.py`, `wslib/templates/architecture-review.txt` and `review-dimension.txt`.

Run: `python3 ws.py check --staged` exited 0, so the printed template equals its file, and no stored eval record hashes this page. The page is not on the `review_index` check's `required` list. Verified. A probe dispatched `architecture-review` end to end in a throwaway repository with the test suite's stand-in agent, outside this worktree.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | Steps, step 5 | Blocking. Step 5 says: when the reply lacks either closing line, "dispatch one more fresh reviewer with the same command, which starts the one retry". The template file's `closes:` line is `Big picture:` alone. A reply that holds `Big picture:` and lacks `Invariants checked:` is recorded `closed`, and the same command then refuses: "architecture-review already has a closed reply at <tip>: one session per dimension per tip". So for that half of the case the command fails, and the page's stop rule, "two reviewers in a row miss a closing line", cannot be reached. Verified: a probe dispatched the template with that reply, saw outcome `closed`, and saw the second dispatch refused with that message. | fixed: the template now owes both lines (`closes: Invariants checked: | Big picture:`), and a reply missing either is recorded `no-closed-report`, so the same command starts the retry; tests `ClosingLineTests`. |
| 2 | step | Steps, step 4; The big-picture pass, step 1 | Not blocking. Step 4 tells a dispatched reviewer it has no shell, and points it to `.dispatch/change.diff` and its folder for the diff and the files. The same step still says to list decision records with `grep -l "status: accepted" docs/decisions/*.md`, and the big-picture pass finds callers with `python3 tools/symbols.py NAME src` and `git grep -n NAME`. A dispatched reviewer has Read, Grep and Glob, so it must map the first and last to its Grep tool itself, and has no way to run `tools/symbols.py`. The page should name the tool form, or say a dispatched reviewer uses Grep and Glob for each. Verified: `ClaudeCode.READ` and `DENY` in `wslib/dispatch.py`. | fixed: step 4 now tells a dispatched reviewer to use Grep and Glob in place of each command, and names the forms. |
| 3 | step | Steps, steps 6 and 9 | Not blocking. The dispatch writes a dispatch record under `docs/records/reviews/dispatches/<branch>/`, which the edit ledger holds. Step 9 commits the plan or nothing, and step 6, for someone else's pull request, commits nothing. Neither says what becomes of the dispatch record, so it stays untracked in the working copy. Verified: `_start` and `_write` in `wslib/dispatch.py` write it on every dispatch. | fixed: step 3's output says where the dispatch record is, to commit it with the plan in step 9 or delete it after the report when nothing is committed. |

## Checked with no finding

- contradiction: "When it runs" and step 4 agree with the orchestrator's dimensions table and with the `review-dimension` template, whose guide choice is "step 4 of docs/playbooks/architecture-review.md". Step 3's `--tier driver` matches the template's fixed tier, and the template text equals its file. Verified, read and `python3 ws.py check --staged`.
- trigger: the purpose line, the In short line, the "When it runs" bullets and INDEX.md's row still route a diff of code here and a plan to red team review. Verified, read.
- enforcement: the Rules rows are unchanged. The row "The dispatch's first line names its tier" keeps `handoff_tier#no tier named`, which still holds a hand-written dispatch; the template parser holds a dispatched one. Verified, read.
- placement: step 3 links fresh context for critics instead of restating it. Verified, read.
- eval-case: the page is `proof: unproven` with `prove-by: M6`. Verified.
