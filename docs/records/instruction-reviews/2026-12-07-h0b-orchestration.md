---
kind: record
last-reviewed: 2026-12-07
covers: docs/orchestration.md
reviewed-at: 1dcf352, with the uncommitted change of the m4/h author
---

# Instruction review: docs/orchestration.md

This records the instruction review of M4 slice H0b's change to the orchestration page, for its author and whoever works down it.

**In short:** 1 finding, not blocking: 1 contradiction.

## Scope

In scope: the diff against cec5308 to this page. In "The binding", it narrows the claim on where a model is named to a tier's model, and says where the evals' model is set. The whole page was read for lines the change makes stale.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/decisions/0014-three-tiers-bound-in-one-place.md`, `evals/README.md`, the `tiers` and `eval_record` entries of `workspace.json`, `eval_model` in `evals/run.py`, and `mixed` in `parts/eval_record.py`. Nothing was run: the session has no shell.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "The binding" | Not blocking. The page now says the evals run on one fixed model, which the manifest's `eval_record` entry names. Decision 0014, which the index links beside this page, says "The eval harness picks the model for its runs on its own". That is no longer true: `run.py` reads the manifest and has no model of its own to fall back on. This page is right, so add a dated amendment to decision 0014, as its kind requires. Verified, read. | queued for this slice's next page commit: decision 0014 gets a dated amendment, with a review of its own. |

## Checked with no finding

- step: the entry the page names exists and holds a full id, `claude-haiku-5-5`, so "Read the current values there" can be followed. Verified, read.
- trigger: the purpose and **In short** lines are unchanged and still fit: the binding still governs handed-off work, and the evals' model is named as outside it. Verified, read.
- enforcement: "a new one there means every case is recorded again" holds for the gated records: `mixed` refuses a record whose runs name another model than the manifest's. Verified, read.
- placement: two short facts on the evals' model keep the sentence before them true, and the detail stays on the parts and eval pages. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M4`. Verified, read.
