---
kind: record
last-reviewed: 2026-12-08
covers: docs/playbooks/review-orchestrator.md
reviewed-at: f4390e2
---

# Instruction review: docs/playbooks/review-orchestrator.md

This records the instruction review of the review orchestrator as M4 slice L5 joins main at db61276, for the slice's author.

**In short:** no findings.

## Scope

In scope: the diff against db61276 to this page, in `.dispatch/change.diff`. It changes the paragraph under "The template files": teach-back's grader and follow-up are named and the grader's template linked, only the person's command sends them, and the sentence on tiers is reworded. The whole page was read for lines that disagree with it, mainly "The mark" and its paragraph on the gate, which main's side changed for the merge policy.

Read beside it: `AGENTS.md`, `INDEX.md`, the teach-back playbook, orchestration, decisions 0023 and 0024, procedure endings, and the open rows of `docs/records/defects.md` dated 2026-12-08. Code read: `wslib/dispatch.py` (`dispatch`, `_start`, `_run`, `replied`), `wslib/teachback.py`, `wslib/mark.py` (`marks`, `status`, `gate`, `_teach_back`), and both `teach-back-*.txt` templates.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: "The gate" says that where the policy is `person`, a person publishes until slice Z changes the contract, and that `ws.py ready` refuses a head with no passed teach-back mark. The gate now reads that mark, so both halves hold. The review mark's reader lists only `<12 characters>.json`, so a teach-back mark in the same folder is never reported as a forged review mark. The rows of the defect register on this page, such as who merges an engine change, are owned by the pull request after L5 and not counted again. Verified, read.
- step: the paragraph does not ask an agent to send teach-back's templates, and says what becomes of a session an agent starts from one. `dispatch` refuses a tier below the one a template names, as the reworded sentence says. Verified, read.
- trigger: the purpose line, the **In short** line and "When it runs, and which page wins" are unchanged. Verified, read.
- enforcement: no hook or command refuses an agent's `python3 ws.py dispatch teach-back-grader`, and the page claims none: it says such a session never counts. That holds, since only `ws.py teach-back` writes a mark, and the mark names its sessions. Verified, read.
- placement: the paragraph lists every template file, and leaves teach-back's method to its playbook, which it links. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M6`. Verified, read.
