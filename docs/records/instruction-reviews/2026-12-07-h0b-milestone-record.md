---
kind: record
last-reviewed: 2026-12-07
covers: docs/templates/milestone-record.md
reviewed-at: 1dcf352, with the uncommitted change of the m4/h author
---

# Instruction review: docs/templates/milestone-record.md

This records the instruction review of M4 slice H0b's change to the milestone record template, for its author and whoever works down it.

**In short:** 1 finding, blocking: 1 step.

## Scope

In scope: the diff against cec5308 to this page, which changes the evidence cell of the red team row in the skeleton's "Outside checks" table. The whole page was read.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/red-team-review.md`, `docs/templates/hand-off-plan.md`, the kinds table of `docs/layout.md`, `parts/page_kinds.py`, and the front matter of `docs/milestones/m3.md`. Nothing was run: the session has no shell.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "Skeleton", the front matter | Blocking. A record copied from the skeleton into `docs/milestones/` cannot be committed. The skeleton has no `kind` key, and `page_kinds` fails a page under `docs/` without one. Its `status: in progress` is not a status the check accepts for a milestone, which is `open` or `signed off`. So the commit fails twice, the second time only after the first is fixed. The text predates this change. Write `kind: milestone` and `status: open`. Verified, read: `STATUS` and `_kind_findings` in `parts/page_kinds.py`; `docs/milestones/m3.md` carries `kind: milestone`. | fixed: the skeleton has `kind: milestone` and `status: open`. |

## Checked with no finding

- contradiction: the changed cell names the two places the red team page and the hand-off plan template now allow. Verified, read.
- trigger: the purpose and **In short** lines are unchanged and still say when the record is written and closed. Verified, read.
- enforcement: the page has no rules table, and the change adds no must or never. Verified, read.
- placement: the cell says where the evidence is and restates no rule. Verified, read.
- eval-case: a template carries no proof mark, and the change asks no new behavior of an agent. Verified, read.
