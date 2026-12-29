---
kind: record
last-reviewed: 2026-12-07
covers: docs/orchestration.md
reviewed-at: 021a80e, with the uncommitted change of the author
---

# Instruction review: docs/orchestration.md

This records the instruction review of the teach-back change to the orchestration page, for its author and whoever works down it.

**In short:** 1 finding, none blocking: 1 enforcement.

## Scope

In scope: the uncommitted diff against 021a80e to this page. It changes the list of recurring briefs under "Fresh context for critics", from "the teach-back grader" to "teach-back's grader and follow-up, which only a person's `python3 ws.py teach-back` sends". The rest of the page was read for lines the change makes stale.

Read in the worktree: `dispatch`, `_start`, `_run` and `command` in `wslib/dispatch.py`, the `dispatch` and `teach-back` arguments in `wslib/runner.py`, `wslib/teachback.py`, both `wslib/templates/teach-back-*.txt` files, and `parts/person_only.py`. Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/teach-back.md`, and "The round" and "The template files" in `docs/playbooks/review-orchestrator.md`.

This session has no shell, so no check or test was run. "Verified" below means read in the file named.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | enforcement | "Fresh context for critics", the paragraph on `python3 ws.py dispatch`, and "What enforces this" | Not blocking. The new clause says "only a person's `python3 ws.py teach-back` sends" the two briefs. Read as a rule, it has no row in this page's table, nor in the rules tables of teach-back or the review orchestrator. Read as a fact, nothing makes it so: `python3 ws.py dispatch teach-back-grader` takes the template like any other, and `person_only` refuses `teach-back`, not `dispatch`. What holds is narrower: a session started that way gets the label `teach-back-grader`, which no teach-back mark accepts. The review orchestrator says that much, "a session an agent starts from one never counts", and this page does not. Adding that clause, or a `prose` row on the page that owns the rule, would fix it. Verified, read: `command` in `wslib/dispatch.py` has no test on the template's name, `PERSON_ONLY` in `parts/person_only.py` lists no `dispatch`, and `verify` in `wslib/teachback.py` wants a label `teach-back-N`. | fixed: the clause says what holds, that such a session never counts |

## Checked with no finding

- contradiction: the list now names both teach-back templates, as `wslib/templates/` holds them and as "The template files" on the review orchestrator lists them. What the paragraph says next holds for both: a clean worktree at the tip, since neither carries pages, and edit tools off, since neither writes a record. Verified, read.
- step: the clause asks an agent to run nothing, and the command it names exists. Verified, read.
- trigger: the purpose line and the **In short** line are unchanged and still describe tiers and handoffs. Verified, read.
- placement: the change is one clause in a list that was already here, and the procedure stays on the teach-back playbook. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M4`. Verified, read.
