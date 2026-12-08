---
kind: record
last-reviewed: 2026-12-08
covers: docs/code-review.md
reviewed-at: 0323e5c, with the uncommitted change of the M4 slice L4 author
---

# Instruction review: docs/code-review.md

This records the instruction review of M4 slice L4's third fix round on the code review page, for its author.

**In short:** no findings.

## Scope

In scope: the uncommitted diff against 0323e5c to this page, in `.dispatch/change.diff`. It changes one sentence of step 5 under "On your own branch": a declined blocking finding of the marked round also names where the defect now lives, as step 3 says. The rest of the page was read for lines the change makes stale.

Read in the working folder, which holds 0323e5c: `wslib/mark.py` (`declined_without_basis`, `_ticket_shown`, `declined_without_home`, `refusals`), `tests/test_finding_lifecycle.py` (`DeclinedRowTests`, `RefusalAdviceTests`), and the blocking-row tests of `tests/test_review_mark.py`. Pages read beside it: `AGENTS.md`, `INDEX.md`, `README.md`, `docs/playbooks/review-orchestrator.md` ("The mark", "The finding lifecycle"), and the page's earlier record `2026-12-07-l4r2-code-review.md`.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named.

Seen outside the change, and not recorded as a finding: "What runs" still says five sides are always reviewed, where the review orchestrator's scale rule starts fewer for some ranges. `2026-12-07-l4r2-code-review.md` noted the same. Verified, read.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the sentence matches the code. `refusals` asks a blocking row of the marked round for a ticket shown or an acceptance, through `declined_without_basis`, and asks every declined row for a place, through `declined_without_home`. "As step 3 says" carries the one difference by dimension: for a security or architecture finding the ticket is the place, and for any other it is not. It agrees with "The mark" on the review orchestrator. Verified, read.
- step: a person can act on the sentence. Step 3 says what the place may be, and links the finding lifecycle for the whole form. The cases of `test_a_blocker_this_round_reported_passes_only_declined_with_a_key_or_an_acceptance` refuse a ticket with no place and pass one with a place, as the sentence says. Verified, read.
- trigger: the purpose line, the **In short** line and the page's `INDEX.md` row are unchanged, and the change adds no topic. Verified, read.
- enforcement: the new condition is one `python3 ws.py review mark` refuses without, as the same step says two sentences later. The rules table is unchanged. Verified, read.
- placement: the step sums up the rule in plain words and links "The mark", which owns it. The page is not in the always-loaded layer. Verified, read.
- eval-case: the page is `kind: reference`, which carries no proof mark. The behavior it points to sits on the review orchestrator, which is unproven with `prove-by: M6`. Verified, read.
