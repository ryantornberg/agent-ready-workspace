---
kind: record
last-reviewed: 2026-12-07
covers: docs/code-review.md
reviewed-at: 084037e, with the uncommitted change of the M4 slice L4 author
---

# Instruction review: docs/code-review.md

This records the instruction review of M4 slice L4's latest change to the code review page, for its author and whoever settles its findings.

**In short:** 1 finding, not blocking: 1 step.

## Scope

In scope: the uncommitted diff against 084037e to this page, in `.dispatch/change.diff`. It changes one clause of step 3 under "On your own branch": a decline names the file that holds the defect or a register row, or for a security or architecture finding its ticket. The rest of the page was read for lines the change makes stale, step 5 and the rules table among them.

Read in the working folder, which holds 084037e: `wslib/mark.py` (`declined_without_basis`, `_ticket_shown`, `declined_without_home`, `refusals`), `wslib/defects.py` (`register`, `quoted`, `deferred_problem`) and `tests/test_finding_lifecycle.py` (`DeclinedRowTests`). Pages read beside it: `AGENTS.md`, `INDEX.md`, and `docs/playbooks/review-orchestrator.md` ("The dimensions", "The mark", "The finding lifecycle").

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; how a reader would take a sentence is marked inferred.

Seen outside the change, and not recorded as a finding: "What runs" says "Five sides are always reviewed: code, architecture, security, test adequacy and reuse". The review orchestrator's "A review scales to its diff" starts code and test adequacy alone for a range of tests, and starts reuse only when the range adds a file or a function. Verified, read. The line was the same before this change.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "On your own branch", step 3 | Not blocking. The new clause says a decline of a security or architecture finding names "its ticket". The ticket's key alone is refused: the finding lifecycle and `python3 ws.py review mark` also need a quote from the ticket or a comment id. `_ticket_shown` asks for both, and `DeclinedRowTests` holds a security row with "declined: tracked as SEC-12" as refused. Step 5 asks for the quote or comment id only for a blocking finding the marked round reported, and otherwise says just "no ticket or signed-off acceptance behind it". So a person who declines a should-fix security finding gives the agent a key and no quote, and is asked again when the mark refuses. The step links the lifecycle, which gives the whole form, so an agent that follows the link asks for the quote first. Write "its ticket, with a quote from it or a comment id". Verified, read: steps 3 and 5, the lifecycle's decline row, `_ticket_shown` and the test's cases. Inferred: what the person gives. | fixed: the clause asks for a quote from the ticket or a comment id |

## Checked with no finding

- contradiction: the clause's three places match `declined_without_home`, which takes a path HEAD holds, a register row by its Where cell, or a ticket for a security or architecture row only. Step 5's "passes only when you decline it with a ticket key and a quote" states a needed condition for a blocking finding, and the same step lists "a decline names no place where the defect now lives" as a refusal of its own, so a blocking code finding with a ticket alone is refused as steps 3 and 5 read together. The clause leaves out that the file or row must be committed; the page is the plain-words version, and the lifecycle it links says so. Verified, read.
- trigger: the purpose line, the **In short** line and the `INDEX.md` row "What the code review checks; answering a review comment" are unchanged, and the change adds no new topic. Verified, read.
- enforcement: the change adds no must or never. The refusals step 5 lists are each called in `refusals` in `wslib/mark.py`, and the rules table is unchanged. Verified, read.
- placement: the clause sums up the rule in plain words and links the finding lifecycle that owns it. The page is not in the always-loaded layer. Verified, read.
- eval-case: the page is `kind: reference`, which carries no proof mark. The behavior it points to sits on the review orchestrator, which is unproven with `prove-by: M6`. Verified, read.
