---
kind: record
last-reviewed: 2026-12-08
covers: docs/playbooks/red-team-review.md
reviewed-at: 9ad1400, with the uncommitted change of the m4/h author
---

# Instruction review: docs/playbooks/red-team-review.md

This records the instruction review of the red team playbook as slice H0b joins it with main, for its author and readers of the result.

**In short:** 1 finding, not blocking: 1 contradiction, between main's section on the outside check and the branch's step 5.

## Scope

In scope: the page's change since the base commit `ea5fdb1`: step 5, on where a hand-off plan's triage goes, and the rules row that holds it. The whole page was read, above all main's section "A milestone's outside check" beside the branch's step 5.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/templates/hand-off-plan.md`, `docs/templates/milestone-record.md`, `docs/orchestration.md`, the diff of `docs/size-the-work.md`, and this page's record of 2026-12-07. The outside check's template file is on main and not in this folder, so it was read in the lines the diff shows as removed. The other pages the contract and the index link to were not opened.

The session had no shell and no web access. "Verified" below means read in the file named; nothing was run. The source under "References" was not opened, so that it says what the page credits it for is inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "A milestone's outside check", the bullet "What it writes", against step 5 | Not blocking. The bullet says step 5 writes the triage in the record's Disposition column, "as for any document that is not a hand-off plan". That described main's step 5, which sent a plan's triage to the plan's own table. The joined step 5 makes the Disposition column the place for every document, a hand-off plan included, and the plan's table the alternative. So the bullet now implies that a plan's triage does not go in the record, which step 5 and the hand-off plan template's rule 4 both make the default. A milestone's triage still goes to the right place. Verified: both passages, and rule 4 of the template. Suggested: "Step 5 writes the triage in the record's Disposition column." | fixed: the clause is gone. |

## Checked with no finding

- step: step 5 gives a default place and says what a plan does instead, and "The record" defines the Disposition column. Verified.
- trigger: the purpose line, the **In short** line and "When it runs" cover both forms, and the change does not touch them. Verified.
- enforcement: the two musts of step 5, one place for every finding and a link under the plan's Red team heading, have a rules row tagged `prose`. Verified.
- placement: where the triage goes is part of the author's protocol. The change adds no guidance on how to attack, which the page forbids. Verified.
- eval-case: the page is marked unproven with `prove-by: M9`. Verified.

Also checked, and true:

- **The other pages on the triage.** Step 5 agrees with the hand-off plan template's rule 4 and its skeleton, and with the three places in size the work. Verified.
- **The outside check's template.** The page prints main's `wslib/templates/red-team-milestone.txt` with the same words. Verified by reading the two; the `dispatch_templates` check was not run.
