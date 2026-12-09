---
kind: record
last-reviewed: 2026-12-08
covers: docs/playbooks/architecture-review.md
reviewed-at: 0323e5c, with the uncommitted change of the M4 slice L4 author
---

# Instruction review: docs/playbooks/architecture-review.md

This records the instruction review of M4 slice L4's third fix round on the architecture review playbook, for its author.

**In short:** 1 finding, not blocking: 1 step.

## Scope

In scope: the uncommitted diff against 0323e5c to this page, in `.dispatch/change.diff`. It adds one sentence to step 7, "Settle each finding": a finding that is a row of a review round's findings record is settled as the finding lifecycle says instead. The rest of the page was read for lines that disagree with it, "When it runs", steps 8 and 9 and the rules table among them.

Read in the working folder, which holds 0323e5c: `wslib/mark.py` (`BASIS_DIMENSIONS`, `declined_without_basis`, `declined_without_home`, `refusals`), `tests/test_finding_lifecycle.py` (`DeclinedRowTests`), and the decline tests of `tests/test_review_mark.py`. Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/review-orchestrator.md`, `docs/code-review.md`, `docs/orchestration.md`, `docs/procedure-endings.md`, and step 6 of the reviewer's steps in `docs/playbooks/reuse-checklist.md`, which holds the same sentence.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; how an author would act is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "Steps", step 7, "Settle each finding" | Not blocking. The new sentence sends an author with an architecture row of a round to the finding lifecycle, and that section does not give the one condition special to declining such a row. Its decline rule asks for a place: a committed file or folder, or a register row, or the ticket with a quote or comment id. But `python3 ws.py review mark` also refuses a declined security or architecture row, at any severity, that has neither a ticket shown nor an acceptance with a developer's initials and an ISO date. Only "The mark" states that, in its own bullet. So an author who declines an architecture row with a file and a reason has done what step 7 and the lifecycle's rule say, and the mark then refuses the row. The reuse checklist's matching sentence spells out what its own rows need; this one does not. Add it here, such as "there a declined architecture row also needs a ticket with a quote or comment id, or a person's initials and an ISO date, as the mark says", with a link to "The mark", or state it in the lifecycle's decline rule. It is not marked blocking because the mark stops the row and its refusal names the missing form, so no sign-off is skipped. Verified, read: step 7, the lifecycle table, the mark's bullets, `declined_without_basis`, and `test_a_security_row_reopened_twice_still_needs_its_basis`, which holds a security row declined with a path alone as refused; `BASIS_DIMENSIONS` holds architecture beside security. Inferred: that an author reads the lifecycle section and not "The mark" before settling. | fixed in the finding lifecycle's decline rule, which step 7 links: it gives the condition on a declined security or architecture finding |

## Checked with no finding

- contradiction: "instead" replaces the three dispositions before it, which the mark would refuse for a round's row: `fixed` with no check named, and `deferred to <where>` with no register row. The sentence after it, that a finding against a non-declinable invariant is never declined, still applies to both cases, and the rules table says the same. "When it runs" already leaves a full review's settling to the review orchestrator's page, which is where the new sentence points. Verified, read.
- trigger: the condition, "a row of a review round's findings record", tells a round's finding from one of an architecture review asked for alone, whose reply is no such record. The purpose line, the **In short** line and the page's `INDEX.md` row are unchanged. Verified, read.
- enforcement: the sentence adds no must or never of its own. The lifecycle's rules it links state what `review mark` refuses. Verified, read.
- placement: the sentence links the lifecycle and restates none of it, and no rule of `docs/procedure-endings.md` is newly restated. The page is not in the always-loaded layer. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M6`. Verified, read.
