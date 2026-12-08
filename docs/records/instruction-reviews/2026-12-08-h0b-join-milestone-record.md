---
kind: record
last-reviewed: 2026-12-08
covers: docs/templates/milestone-record.md
reviewed-at: 9ad1400, with the uncommitted change of the m4/h author
---

# Instruction review: docs/templates/milestone-record.md

This records the instruction review of the milestone record template as slice H0b joins it with main, for its author and readers of the result.

**In short:** 1 finding, not blocking: 1 step. The template never says to change the status at sign-off.

## Scope

In scope: the page's change since the base commit `ea5fdb1`, which is the skeleton's front matter: `kind: milestone` and `status: open`. The whole page was read, with main's evidence cell for the red team row.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/red-team-review.md`, `docs/templates/hand-off-plan.md`, the milestone lines of `docs/layout.md` and `docs/maintain-the-workspace.md`, the status values in `parts/page_kinds.py`, `parts/proof.py` in part, the status lines of the three signed-off records in `docs/milestones/`, and this page's record of 2026-12-07. The other pages the contract and the index link to were not opened.

The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "Skeleton", the front matter and "Sign-off"; the **In short** line, "closed when the person signs off" | Not blocking. The skeleton now starts at `status: open`, and nothing on the page says what closes it. An agent that fills "Signed off by" and leaves the status alone has a record that reads as signed off and is not. The `proof` check reads only the front matter line `status: signed off`. So it would not fail the pages the milestone was to prove, nor the milestone left in `building`. The value is in layout's table of keys. A search of the pages under `docs/` for an instruction to set it found none; the hand-off plan template does give the like step for a plan's approval. Verified: `_signed_off` in `parts/proof.py`, the page, and rule 5 of the hand-off plan template. Inferred: that no other page says it, from the search. Suggested, under "Sign-off" in the skeleton or in the **In short** line: "On sign-off, set `status: signed off` and take the milestone out of `building` in the same commit", with a link to the "Leaving `building`" duty on maintain the workspace. | fixed: the **In short** line says what closes the record. |

## Checked with no finding

- contradiction: `kind: milestone` and `status: open` are values layout and `page_kinds` accept. The red team row's evidence cell agrees with the red team page, which puts a milestone's triage in the record. Verified.
- trigger: the purpose and **In short** lines are unchanged and say when the record is written and closed. Verified.
- enforcement: the page has no rules table, and the change adds no must. "Numbers come from records and commands, never from memory" has no enforcement stated; it is not in this change, and a template's opening is not a rules table. Verified.
- placement: the front matter belongs in the skeleton, and the page restates no rule. Verified.
- eval-case: a template carries no proof mark, and the change asks no new behavior of an agent. Verified.

Also checked, and true: the evidence cell's link is written for a record in `docs/milestones/`, and resolves from there to the heading "A milestone's outside check". Verified by reading; the `links` check was not run.
