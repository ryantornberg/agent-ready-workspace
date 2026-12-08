---
kind: record
last-reviewed: 2026-12-05
covers: docs/code-review.md
reviewed-at: faac11a, with the uncommitted change of the M4 slice L4 author
---

# Instruction review: docs/code-review.md

This records the instruction review of M4 slice L4's change to the code review page, for its author and whoever works down its findings.

**In short:** 2 findings, none blocking: 1 contradiction, 1 step.

## Scope

In scope: the uncommitted diff against cec5308 to this page, which is steps 2, 3 and 5 under "On your own branch". Step 2 now says what the report shows, including at most five nits. Step 3 now defers to an open defect register row and settles each finding as the finding lifecycle says. Step 5 now lists the mark's three new refusals. The rest of the page was read for lines the change makes stale, including the rules table and "When you receive a review".

Read in the working folder: `wslib/mark.py` (`declined_without_basis`, `FIX_CLAIM`, `Checks`, `fixed_without_check`, `declined_without_home`, `refusals`), `wslib/defects.py` (`register`, `quoted`, `deferred_problem`), `wslib/collect.py` (`shown`, `report`), `parts/page_kinds.py`'s review-date rule, `docs/decisions/0006-what-proven-means.md`, and the diff in `.dispatch/change.diff`. Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/review-orchestrator.md` (steps 8 to 10, the paragraph after the steps, "The mark", "The finding lifecycle", the templates and the rules table).

The session had no shell, so nothing was run. Evidence marked verified was read in the files named. What a command would do, or how a reader would take a sentence, is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "On your own branch", step 2 | Not blocking. Step 2 says the report puts "Decisions come first, then every security and architecture finding above a nit, then at most five nits of any kind". The qualifier "above a nit" attaches only to the security and architecture findings, so "Decisions come first" reads as every decision row. The review orchestrator's step 10 says otherwise: "a security, architecture or decision row is reported in full only above a nit", and a nit counts toward the five whatever its kind. `shown` in `wslib/collect.py` sorts the round's rows by severity alone. So a decision nit past the fifth nit lands in the count, not the list. When a round has more than five nits and one is a decision, a person who reads this page expects to see every decision, and may not look in the record for the one left in the count. Verified, read: step 2, the orchestrator's step 10 and its lifecycle row on five nits, and `shown`. Inferred: how a person reads the sentence. | fixed: step 2 now says decisions above a nit come first, and that the five nits may include a decision. |
| 2 | step | "On your own branch", step 3 | Not blocking. Step 3 says "a deferral quotes the register row". The finding lifecycle and `python3 ws.py review mark` ask for something narrower: the row's Where cell, quoted whole in double quotes. `deferred_problem` in `wslib/defects.py` passes a deferral only when `quoted` finds an open row's Where cell, read plain, directly inside the quotes. A quote of the row's defect text, or of the whole row, is "the Where cell of no row", so the mark refuses it. The sentence links the lifecycle, which gives the form, and the refusal names the fix, so an agent that follows either writes it right. Verified, read: step 3, the lifecycle's deferral row, `quoted` and `deferred_problem`. Inferred: that a reader takes "the register row" to mean the row's text, not its Where cell. | fixed: step 3 now says a deferral quotes the register row's Where cell whole. |

## Checked with no finding

- contradiction: step 5 says a blocking finding the marked round reported "passes only when you decline it with a ticket key and a quote ... or with your initials and the date". Since `declined_without_home` refuses a decline that names no place, initials and a date alone no longer pass. The sentence states only a condition that must hold, not one that is enough, and the same step lists "a decline names no place where the defect now lives" among the refusals, so the two hold together. The orchestrator's mark section takes the same shape. Step 3's three forms match the lifecycle's rows. Step 3 still omits `duplicate of row N`, as it did before the change, and the mark does not count that disposition as a fix, so it needs no check. Verified, read.
- trigger: the purpose line and **In short** line are unchanged. "How to act on what it finds" still covers settling a finding. The `INDEX.md` row, "What the code review checks; answering a review comment", still routes here, and the review orchestrator still sends a person here for the plain-words version. Verified, read.
- enforcement: step 5's three new refusals, a fix with no check, a decline with no place and a deferral with no open register row, are `fixed_without_check`, `declined_without_home` and `deferred_problem`, each called for every row in `refusals` in `wslib/mark.py`. Step 2's "The record keeps every finding" holds through the mark's refusal of a missing or added row. The page's rules table is unchanged, and its `review_gate` tag still names a case for the mark gate. Verified, read.
- placement: steps 3 and 5 sum up the finding lifecycle and the mark's refusals in plain words and link both. That is this page's role, since the orchestrator names it as "the plain-words version, without the steps". No rule from procedure endings is restated, and the page is not in the always-loaded layer. Verified, read.
- eval-case: the page is `kind: reference`, which decision 0006 gives no proof mark. The behavior it points to, writing each disposition in the lifecycle's form and reporting five nits, sits on the review orchestrator, which is unproven with `prove-by: M6`. The page's `last-reviewed` date, 2026-11-30, is inside `page_kinds`'s 180 days. Verified, read.
