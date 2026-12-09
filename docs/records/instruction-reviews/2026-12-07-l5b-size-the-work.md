---
kind: record
last-reviewed: 2026-12-07
covers: docs/size-the-work.md
reviewed-at: 021a80e, with the uncommitted change of the author
---

# Instruction review: docs/size-the-work.md

This records the instruction review of the second teach-back change to the sizing page, for its author and whoever works down it.

**In short:** 0 findings.

## Scope

In scope: the uncommitted diff against 021a80e to this page, which adds "then the person explains the plan back, as teach-back says" to the Slice row of "The four phases". The rest of the page was read for lines the change makes stale, step 2 of "The feature ladder" first.

Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/teach-back.md`, `docs/playbooks/red-team-review.md`, `docs/templates/hand-off-plan.md`, and the catalog in `docs/playbooks/README.md`.

This session has no shell, so no check or test was run. "Verified" below means read in the file named.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the row now gives the order step 2 of "The feature ladder" and steps 4 and 5 of the hand-off plan template give: red team and triage, then the teach-back, then the approval. "A person holds two gates" still holds, since teach-back says it is not an approval. A person may approve without one, as teach-back's step 2 says, and the row defers to that page. Verified, read.
- step: the link resolves to a page that exists, and that page gives the command, who runs it, and what to do with no answer. Verified, read.
- trigger: the purpose line, the **In short** line and the gate are unchanged. A plan that does not come through the feature ladder still reaches teach-back, through the hand-off plan template the ladder's Plan rung links. Verified, read.
- enforcement: the row adds no must or never of its own; the rules on who runs the command are in teach-back's table. Verified, read.
- placement: the row adds one clause and a link, and restates none of teach-back's steps. Verified, read.
- eval-case: the page and its two procedure sections are marked unproven with `prove-by` M9. Verified, read.
