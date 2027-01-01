---
kind: record
last-reviewed: 2026-12-07
covers: docs/playbooks/red-team-review.md
reviewed-at: 1dcf352, with the uncommitted change of the m4/h author
---

# Instruction review: docs/playbooks/red-team-review.md

This records the instruction review of M4 slice H0b's change to the red team playbook, for its author and whoever works down it.

**In short:** 1 finding, not blocking: 1 enforcement.

## Scope

In scope: the diff against cec5308 to this page. It changes step 5, so that a hand-off plan's triage goes in each record's Disposition column or in the plan's own table. The whole page was read.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/templates/hand-off-plan.md`, `docs/size-the-work.md`, `docs/orchestration.md`, `docs/procedure-endings.md`, H0b's section of M4's plan, `parts/review_records.py`, and the diffs of both red team acceptance tests. Nothing was run: the session has no shell. The source under "References" was not opened, since the session has no web access, so that it says what the page credits it for is inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | enforcement | "Steps", step 5; "Rules" | Not blocking. Step 5 gains two musts: use one place for every finding of the plan, and link the record under the plan's Red team heading either way. Neither has a row in the rules table here or in the hand-off plan template's, so no enforcement is stated. A later round is where an author would break the first, by putting round 1 in the table and round 2 in its record. Add one row, tagged `prose`, on the page that is to own the rule. Verified, read. | fixed: a rules row holds both, tagged `prose`. |

## Checked with no finding

- contradiction: step 5 agrees with the hand-off plan template's rule 4 and the three places in size the work. "The red team writes only its record" still holds, since the author writes the dispositions. Step 1's note that the red team table is filled later still holds for a plan that keeps one. Verified, read.
- step: step 5 gives a default, the record's Disposition column, and "The record" defines that column. No guard refuses the author's edit there: `review_records` covers only folders under `docs/records/reviews/`. Verified, read.
- trigger: the purpose line, the **In short** line and "When it runs" are unchanged and still fit. Verified, read.
- placement: where the triage goes is part of the author's protocol. The change adds no guidance on how to attack, which the page forbids. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M9`, and both its cases' hidden tests now accept either place. Verified, read.
