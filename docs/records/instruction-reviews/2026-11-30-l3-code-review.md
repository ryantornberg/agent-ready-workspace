---
kind: record
last-reviewed: 2026-11-30
covers: docs/code-review.md
reviewed-at: 840689b, with the uncommitted change of the L3 builder
---

# Instruction review: docs/code-review.md

This records the instruction review of M4 slice L3's change to the code review page, for its author and whoever works down it.

**In short:** 2 findings, none blocking: 2 contradiction.

## Scope

In scope: the uncommitted diff against 840689b to this page: the In short line, steps 1 and 5 under "On your own branch", the two rows removed from "What is planned", and the gate's row of "Rules". The rest of the page was read whole for lines the change makes stale.

Code read in the worktree: `needing`, `machinery_of`, `refusals` and `declined_without_basis` in `wslib/mark.py`; `_pull_request` in `parts/review_gate.py` and its cases; the `direct_push` entry of `workspace.json`. Plan: `docs/plans/m4-fail-closed-guards-review-loop-and-evals.md`, section "L3", criteria 37 to 40. Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/review-orchestrator.md` ("The mark", steps), `docs/playbooks/fix-a-bug.md`, `docs/changing-the-machinery.md` ("What counts as machinery").

Run: `python3 ws.py check` exited 0, so the link to `review-orchestrator.md#the-mark` resolves. Verified.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "On your own branch", the line after the steps | Not blocking. The unchanged line says "Opening, publishing and merging the pull request follow the contract's rules, not this review." Step 1 now says a machinery or code pull request "opens only after a review of its pushed branch has been marked", and `ws.py ready` and `ws.py merge` refuse a head the review gate refuses. Opening, publishing and merging now depend on this review's mark. Say that they follow the contract's rules and, for machinery or code, need the mark. Verified: the page; `_pull_request` in `parts/review_gate.py`; `ready` and `merge` in `wslib/merge.py`. | fixed: the line says the contract's rules hold, and that in this repository the gate also needs this review's mark |
| 2 | contradiction | In short; "On your own branch", step 1 | Not blocking. The In short line says a pull request "that changes the scripts or the code" needs the mark, and step 1 says "the scripts, checks, hooks, CI or the code under `src/`". The gate reads the `direct_push` entry's machinery list. That list also holds `tests/`, `workspace.json`, the agent tools' settings, `evals/cases/`, `baselines/`, `kit/` and `outward-repos.json`. This page's own Rules row says "a machinery path". A person whose branch changes only tests reads step 1 as needing no review, and meets a refusal at the pull request. Say "a machinery path, such as the scripts, checks, hooks, CI, tests or the manifest", and link the page's anchor `changing-the-machinery.md#what-counts-as-machinery`. Verified: `machinery_of` and `needing` in `wslib/mark.py`; the `direct_push` entry printed. | fixed: both name a machinery path, with the scripts, checks, hooks, tests, CI and the manifest as examples, or code under `src/` |

## Checked with no finding

- trigger: the In short line now names `review round`, `review collect` and the mark, and the purpose line still names the reader. INDEX.md's review rows route the person here and the agent to the orchestrator. Verified, read.
- enforcement: the new Rules row's tag, `review_gate#gh pr create --draft on machinery with no mark is refused, naming the mark`, is a case that exists and refuses that command. Step 5's refusals, an open blocker, a changed or removed row, and a declined security or architecture finding with no ticket or acceptance, match `refusals` and `declined_without_basis`. Verified, read.
- placement: step 5 gives the person a plain-words summary and links the orchestrator's "The mark" for the rest. Verified, read.
- eval-case: a reference page for a person; the behavior it names, the mark, is the orchestrator's, which is `proof: unproven` with `prove-by: M6`. `ws.py check`'s `eval_record` raised nothing for this page. Verified.
- The contradiction with `fix-a-bug.md`'s "Gates that need the review machinery wait for M4", which step 1's "on the fix a bug path too" shares, is recorded once, in the review-orchestrator record, finding 6. Verified, read.

## Re-check

A fresh session at the driver tier re-checked the page on 2026-11-30, at f34e739, where the fix round is committed: the page as `git diff 434f429 f34e739 -- docs/code-review.md` changes it, and the code fixes of 1e9765a. Code read at f34e739: `refusals` in `wslib/mark.py`, the `direct_push` entry of `workspace.json`. Run: `python3 ws.py check`, exit 0; `python3 -m unittest tests.test_review_mark`, among 194 tests OK.

| # | Verdict | Evidence |
|---|---|---|
| 1 | Settled. | The line now says opening, publishing and merging follow the contract's rules, and that "in this repository the gate also needs this review's mark, as step 1 says". Verified, read. |
| 2 | Settled. | The **In short** line and step 1 both say "a machinery path, such as the scripts, checks, hooks, tests, CI or the manifest, or the code under `src/`". The link to the machinery list was not added; the examples and the word "such as" are enough for the reader. Verified, read. |

What a fix broke:

- Not blocking, contradiction. Step 5 says "When a round leaves no blocking finding open, the agent marks the reviewed commit", and that the mark "refuses while a blocker is open". The review orchestrator's finding 3 was settled by a code change: `review mark` now also refuses when the marked round itself reported a blocking row, whatever its disposition. So a round whose blocker the author declines or defers leaves none open, and still cannot be marked. Say that a round that reports a blocker is never the marked round. Verified, read: `refusals` in `wslib/mark.py` ("row N is a blocking finding this round reported ... whatever its disposition"), and the test in `tests/test_review_mark.py` that loops over a declined and a deferred blocker.

What the first reading missed: nothing found.
