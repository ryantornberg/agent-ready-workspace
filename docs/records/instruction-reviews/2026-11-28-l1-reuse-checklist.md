---
kind: record
last-reviewed: 2026-11-28
covers: docs/playbooks/reuse-checklist.md
reviewed-at: 0426275, with the uncommitted change of the L1 builder
---

# Instruction review: docs/playbooks/reuse-checklist.md

This records the instruction review of M4 slice L1's change to the reuse checklist, for its author and whoever works down it.

**In short:** 3 findings, none blocking: 2 contradiction, 1 step.

## Scope

In scope: the staged diff against 0426275 to this page: the "When it runs" bullet on the reviewer's half, which now runs when the range adds a file or a function, at the worker tier, started by the orchestrator's round, replying in the advisory template's table. The reviewer's steps and the Rules were read for how that bullet fits them.

Read beside it, as staged: `AGENTS.md`; `INDEX.md`; `docs/playbooks/review-orchestrator.md`, its dimensions table, scale rule and advisory template; `docs/orchestration.md`. Sources: the plan `docs/plans/m4-fail-closed-guards-review-loop-and-evals.md`, section "### L1: Dispatch" and criteria 57 and 58. Code read as staged: `wslib/review.py`, `wslib/dispatch.py`, `wslib/templates/advisory-dimension.txt` and `review-dimension.txt`.

Run: `python3 ws.py check --staged` exited 0, and no stored eval record hashes this page. The page is not on the `review_index` check's `required` list. Verified.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | When it runs; Rules, the row "The reviewer is a driver-tier session"; the reviewer's steps, step 1 | Not blocking. "When it runs" now says the reviewer's half, as a dimension, runs at the worker tier. The Rules row says, with no exception, "The reviewer is a driver-tier session that did not write the change", and step 1 dispatches with `Tier: driver`. Step 1 is for a reuse review asked for alone, which may stay at the driver tier, but the Rules row reads as covering both. It needs the exception labelled, as the orchestrator's dimensions paragraph does. Verified: `tier_of` in `wslib/review.py` and the advisory template's `Tier: worker`. | fixed: the Rules row now labels both tiers: driver for a reuse review alone, worker as a dimension. |
| 2 | contradiction | When it runs | Not blocking. The page says the dispatched reviewer "replies in the table that page's advisory template gives ... then the closing line", meaning step 4's `Reuse: searched <rows>; <n> findings, <m> of them debt.` The advisory template it is sent ends "Reply with a table ..., then the line: Dimension complete: <dimension>". It dropped the blocking template's "then any closing lines your guide asks for". The reviewer gets two orders for the end of its reply, and the template's order is the later and more literal one. Verified: the last lines of `wslib/templates/advisory-dimension.txt` and `review-dimension.txt`. | fixed: the advisory template now says "then any closing lines your guide asks for", and owes `Reuse: searched`, so a reply without it is not closed; test `test_a_reuse_reply_without_its_searched_line_is_not_closed`. |
| 3 | step | The reviewer's steps, step 2; Where to search | Not blocking. A dispatched reuse reviewer has Read, Grep and Glob, and no shell. Step 2 still reads the diff with `git diff BASE..TIP` and files with `git show TIP:PATH`, and the search rows are `python3 tools/symbols.py --contains`, `git grep -n` and `git ls-files`. Architecture review's step 4 gained a sentence telling a dispatched reviewer to read `.dispatch/change.diff` and its folder instead; this page did not. The template names the diff file, so the reviewer can find the diff. It must map the searches to its tools itself, and cannot run `tools/symbols.py`. Verified: `ClaudeCode.READ` and `DENY` in `wslib/dispatch.py`. | fixed: step 2 tells a dispatched reviewer where the diff is and which tool stands in for each search. |

## Checked with no finding

- trigger: "when the range adds a file or a function" matches the scale rule's row and `adds_file_or_function` in `wslib/review.py`, which counts a new file or an added function in code or machinery. That this skips a range adding only a branch or a literal is the plan's settled choice, criterion 57, not a page defect. INDEX.md's row is unchanged and fits. Verified, read.
- enforcement: the Rules rows are unchanged, and "The reviewer's findings are advisory" stays `prose`, which is true; the advisory template's "never blocker" is text the critic is sent, not a check. Verified, read.
- placement: the bullet links the orchestrator for the round and the template instead of restating them. Verified, read.
- eval-case: the page is `proof: unproven` with `prove-by: M6`. Verified.
