---
kind: record
last-reviewed: 2026-12-07
covers: docs/templates/hand-off-plan.md
reviewed-at: 1dcf352, with the uncommitted change of the m4/h author
---

# Instruction review: docs/templates/hand-off-plan.md

This records the instruction review of M4 slice H0b's change to the hand-off plan template, for its author and whoever works down it.

**In short:** 1 finding, not blocking: 1 step.

## Scope

In scope: the diff against cec5308 to this page. It changes rule 4 of "How to use it" and the Red team section of the skeleton, so that a plan's triage may sit in its own table or in each linked record. The whole page was read.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/red-team-review.md`, `docs/size-the-work.md`, H0b's section of M4's plan, and `parts/page_kinds.py` for the front matter a plan needs. Nothing was run: the session has no shell.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "How to use it", rule 4 | Not blocking. The rule gives two places for the dispositions and no default. It names the plan's own table first, and the skeleton ships that table, so an author who reads only the template keeps it. The red team page's step 5, which the rule links, makes the record's Disposition column the default and the plan's table the alternative. Either choice is allowed, so nothing breaks, but the two pages lean opposite ways on the same decision. Name one default in both. Verified, read. | fixed: the rule names the record's Disposition column as the default, as the red team page does. |

## Checked with no finding

- contradiction: rule 3, which says to write "none" rather than delete a section, still holds: rule 4 deletes the table, not the Red team section, which keeps its record link and its triage line. Verified, read.
- trigger: the purpose and **In short** lines are unchanged. Verified, read.
- enforcement: the one-place rule has no row in this page's rules table. The finding is on the red team page's record, so it is counted once. The rows here that name a case are untouched. Verified, read.
- placement: rule 4 says what the author does with the plan and links the red team page for the review itself. Verified, read.
- eval-case: a template carries no proof mark. The red team cases' hidden tests accept a disposition in either place. Verified, read.
