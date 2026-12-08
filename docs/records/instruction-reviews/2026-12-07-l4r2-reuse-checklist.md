---
kind: record
last-reviewed: 2026-12-07
covers: docs/playbooks/reuse-checklist.md
reviewed-at: d347b49, with the uncommitted change of the M4 slice L4 author
---

# Instruction review: docs/playbooks/reuse-checklist.md

This records the instruction review of M4 slice L4's change to the reuse checklist, for its author and whoever works down its findings.

**In short:** 1 finding, none blocking: 1 contradiction.

## Scope

In scope: the diff against d347b49 to this page, in `.dispatch/change.diff`. It adds one sentence to step 6 of the reviewer's steps, "Settle each finding": a finding that is a row of a review round's findings record is settled as the finding lifecycle says instead, where an issue alone is no place for a declined defect to live, and a deferral names an open row of the defect register. The rest of the page was read for lines the change makes stale.

Code read in the working folder: `wslib/mark.py` (`declined_without_home`, `declined_without_basis`, `fixed_without_check`, `_ticket_shown`, `refusals`), `wslib/defects.py` (`register`, `quoted`, `deferred_problem`), and `DeclinedRowTests` in `tests/test_finding_lifecycle.py`. Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/review-orchestrator.md`, `docs/templates/defect-register.md`, `docs/records/defects.md`, `docs/code-review.md`, `docs/procedure-endings.md`, and the wrapper `plugin/skills/reuse-checklist/SKILL.md`.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "The reviewer's steps", step 6, against "The finding lifecycle" and "The mark" in `docs/playbooks/review-orchestrator.md` | Not blocking. The new sentence says that under the finding lifecycle "an issue alone is no such place" for a declined defect to live. The section it links says the opposite: a decline names "the file or folder that holds it, a tracker key, or a defect register row", and "The mark" lists a tracker key the same way, for a row of any dimension. `docs/code-review.md`, step 3 of "On your own branch", also gives "a ticket" as such a place. The code agrees with the new sentence: `declined_without_home` takes a ticket as the place only for a security or architecture row, with a quote or a comment id. So the linked pages are the ones out of date, and an author who follows the link and declines a reuse row with a tracker key gets a refusal from `review mark`. The word "alone" adds to this: it suggests that an issue with a quote would do, and for a reuse row it does not. Correct the two lines in the review orchestrator and the one in code review to say what the code takes. Here, say that an issue is no such place for a reuse finding, with or without a quote, and that the decline names a committed path or a register row. Verified, read: the three pages, `declined_without_home`, and the test cases that refuse "declined: tracked in issue #12" and, for the reuse dimension, a tracker key with a quote. Inferred: the refusal itself; not run. | fixed: step 6 says what a declined row names, and that an issue is no such place with or without a quote. The review orchestrator and code review were corrected in the same commit, uncommitted when this review read them; 2026-12-07-l4r2-review-orchestrator.md and 2026-12-07-l4r2-code-review.md cover them |

## Checked with no finding

- step: the anchor `review-orchestrator.md#the-finding-lifecycle` resolves to a heading there, and that section gives the form of each disposition and the cell it goes in. A deferral that names an open register row is what `deferred_problem` asks for. "When it runs" still sends a round's author to the review orchestrator and keeps the reviewer's steps in full for a reuse review alone, so step 7's copy under the plan's "Results" does not apply to a round's row. Verified, read.
- trigger: the purpose line, the **In short** line, "When it runs", the `INDEX.md` row, the catalog row and the wrapper's description are unchanged, and the new sentence's own condition, a row of a review round's findings record, is one an author can tell. Verified, read.
- enforcement: the change adds no row to the rules table, and the two limits it names are held by `python3 ws.py review mark`, with `python3 ws.py defects check` for the deferral. The rule that a debt finding is always the person's decision still stands for a round's row: the **In short** line and the rules table state it without exception, and the sentence after the new one leaves an unanswered finding open for that person. Verified, read. That an author reads "instead" as replacing the place and form of a disposition, not the person's decision, is inferred.
- placement: the sentence links the lifecycle and names only the two points where it differs from this step; it restates no rule of procedure endings. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M6`. Verified, read.
