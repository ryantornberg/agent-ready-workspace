---
kind: record
last-reviewed: 2026-12-07
covers: docs/templates/hand-off-plan.md
reviewed-at: d13246f, with the uncommitted change of the m4/l5 author
---

# Instruction review: docs/templates/hand-off-plan.md

This records the instruction review of slice L5's change to the hand-off plan template, for its author and whoever works down it.

**In short:** no findings.

## Scope

In scope: the diff against d13246f to this page, which adds the teach-back to rule 5 of "How to use it". The whole page was read for lines the change touches.

Read beside it: `AGENTS.md`, `INDEX.md`, the teach-back playbook, size the work, red team review, the epic folder template, `wslib/templates/teach-back-grader.txt` and `wslib/teachback.py`. Nothing was run: this session has no shell.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: rule 5 gives the order the feature ladder's step 2 gives: red team, teach-back, approval. The opening's "a person approves it. That approval is the only one the building sessions need" still holds, since the teach-back page says a teach-back is not an approval. Setting the status and the approval line afterwards does not end the mark on a branch, since a plan is a record path. Verified, read.
- step: rule 5 links the page that says what to run, that the plan is committed first, and what to do with no answer. The grader reads the plan's goal and its section "Decisions made without asking", and the skeleton has both headings under those names. The command takes a plan in an epic folder too, since `--plan` is any path the commit holds. Verified, read.
- trigger: every plan made from this template reaches the teach-back through rule 5, including one that is not a feature, such as a refactor or a machinery change. Verified, read.
- enforcement: the change adds no must or never, so the rules table needs no new row. Verified, read.
- placement: rule 5 links the teach-back page and restates none of its steps. Verified, read.
- eval-case: a template. The behavior it asks for is on the teach-back page, which is unproven with `prove-by: M6`. Verified, read.
