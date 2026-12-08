---
kind: record
last-reviewed: 2026-12-05
covers: docs/templates/milestone-record.md
reviewed-at: c15dcce, with the uncommitted change of the M4 slice L7 author
---

# Instruction review: docs/templates/milestone-record.md

This records the instruction review of M4 slice L7's fix round to the milestone record template, for its author and whoever works down it.

**In short:** No findings.

## Scope

In scope: the uncommitted diff against c15dcce to this page, as `.dispatch/change.diff` holds it. In the skeleton's "Outside checks" table, the Evidence cell of the "Fresh-session red team" row now points at the red team's record, which holds the triage, and links red team review's section "A milestone's outside check". The rest of the page was read in full for lines the change makes stale.

Read beside it: `AGENTS.md`, `INDEX.md`, and `docs/playbooks/red-team-review.md` as the author left it.

This session had no shell, so it ran nothing. Each verified mark rests on reading the files named.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the new cell agrees with red team review. For a milestone's outside check, step 5 writes the triage in the red team record's Disposition column, so the record is where the triage lives. The section table's "the fresh-session red team with its triage" still holds. Verified, read: red team review step 5 and "A milestone's outside check", the bullet "What it writes".
- step: the link `../playbooks/red-team-review.md#a-milestones-outside-check` resolves from this page, and from `docs/milestones/`, where a record copied from the skeleton lives, since both folders sit directly under `docs/`. The anchor matches the heading "A milestone's outside check". Verified, read.
- trigger: the purpose sentence, the **In short** line and INDEX.md's row, "What a finished milestone records", are unchanged and still fit. Verified, read.
- enforcement: the change adds no must or never. Verified, read.
- placement: the cell names where the evidence is and links the page that owns the procedure, rather than restating how the triage is written. Verified, read.
- eval-case: a template gives a record's shape and asks no new behaviour of an agent; the outside check it points at sits on red team review, marked unproven with `prove-by: M9`. Verified, read.
