---
kind: record
last-reviewed: 2026-12-08
covers: docs/parts.md
reviewed-at: 206b532, with the uncommitted change of the m4/h author
---

# Instruction review: docs/parts.md

This records the instruction review of slice H0b's later change to the parts page, for its author and readers of the result.

**In short:** 1 finding, not blocking: 1 enforcement. The added clause can be read as a refusal the check does not make.

## Scope

In scope: the clause added to the `eval_record` row of "The parts here", on arms recorded before the manifest named a milestone. The rest of the page was read for statements the change makes false, "The manifest" and its `building` row above all.

Read beside it: `AGENTS.md`, `INDEX.md`, `evals/README.md` as changed, decision 0006, `docs/changing-the-machinery.md`, `parts/eval_record.py`, the names and parts of its milestone cases, `evals/run.py`, and the record of this page's review of 2026-12-07.

The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | enforcement | "The parts here", the `eval_record` row, "or they were recorded before the manifest named one and it names one now" | Not blocking. The clause can be read as a condition of its own, not tied to "one arm's files changed". Read so, naming a first milestone would alone make every earlier record stale. The check does not do that: it looks at the milestone only when what an arm is given has changed, and an unchanged record still passes. Finding 1 of the 2026-12-07 review fixed the same misreading for a closed milestone. The comma before "or", and the semicolon in a list that otherwise uses commas, invite it. Verified: the `changed and _closed(record, building)` branch of `run` in `parts/eval_record.py`. Suggested: "It asks for every arm when one arm's files changed and the others were recorded in a milestone no longer being built, or before the manifest named one that it names now. It also asks for every arm when a file they share changed, when a run was made on another model …, or when the arms were recorded in different milestones." | fixed, with the suggested wording. |

## Checked with no finding

- contradiction: read as intended, the clause agrees with the check, with the eval page's "The gate" and with the `building` row, which says `eval_record` reads the list to ask for one arm or for every arm. Verified: `_closed`, and the two cases on runs recorded before any milestone was named.
- step: the change adds no command, and the row's one command is unchanged. Verified.
- trigger: the index sends a reader here for a finding named by its part, and the row still opens with the part's name. Verified.
- placement: what a check refuses belongs in this table, and the detail stays on the eval page. Verified.
- eval-case: the page is marked unproven with `prove-by: M4`, and the change asks no new behavior of an agent. Verified.
