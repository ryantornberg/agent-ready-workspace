---
kind: record
last-reviewed: 2026-12-07
covers: docs/size-the-work.md
reviewed-at: d13246f, with the uncommitted change of the m4/l5 author
---

# Instruction review: docs/size-the-work.md

This records the instruction review of slice L5's change to size the work, for its author and whoever works down it.

**In short:** 1 finding, none blocking: 1 contradiction.

## Scope

In scope: the diff against d13246f to this page, which adds the teach-back to step 2 of "The feature ladder". The whole page was read for lines the change touches.

Read beside it: `AGENTS.md`, `INDEX.md`, the teach-back playbook, the hand-off plan template, red team review and the review orchestrator. Nothing was run: this session has no shell.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "The feature ladder", step 5 | Not blocking, and older than this change. Step 5 says of the review orchestrator: "Its machinery is planned for M4, so until then you follow its steps by hand." That machinery is built: the orchestrator's page has an agent on its own branch run `python3 ws.py review round`, `review collect` and `review mark`. It also says a session briefed by hand never counts, so a feature reviewed by hand gets no mark, and `review_gate` refuses the pull request when it changes code under `src/`. Not blocking, since step 5 sends the agent to that page, whose steps name the commands. Drop the sentence. Verified, read: "What exists today and what is planned", "Collecting" and "The mark" on the review orchestrator's page. M4's plan has slice Z sweep lines like this one; this commit edits the page already. | fixed: the sentence is gone |

## Checked with no finding

- step: step 2 gives the order, red team, then teach-back, then approval, and links the page that holds the commands and what to do with no answer. Its stop, "If the person does not approve, stop and report", still covers both outcomes, since a teach-back is not an approval. Verified, read.
- trigger: the teach-back comes only after the gate has sent the work up, so a small change is not asked for one here. Verified, read.
- enforcement: the change adds no must or never. The teach-back page lets a person approve without one, and nothing here says otherwise. Verified, read.
- placement: the step links the teach-back page and restates none of it. "The four phases" names the person's approval as the gate after "Slice" and leaves the teach-back to step 2, which is an omission and not a conflict. Verified, read.
- eval-case: the page, and the section "The feature ladder", are marked unproven with `prove-by` M9. Verified, read.
