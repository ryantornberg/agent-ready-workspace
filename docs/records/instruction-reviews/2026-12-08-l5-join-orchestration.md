---
kind: record
last-reviewed: 2026-12-08
covers: docs/orchestration.md
reviewed-at: f4390e2
---

# Instruction review: docs/orchestration.md

This records the instruction review of the orchestration page as M4 slice L5 joins main at db61276, for the slice's author.

**In short:** no findings.

## Scope

In scope: the diff against db61276 to this page, in `.dispatch/change.diff`. It changes one sentence under "Fresh context for critics": the recurring briefs now name teach-back's grader and its follow-up, which a person's `python3 ws.py teach-back` sends. The rest of the page was read for lines that disagree with it.

Read beside it: `AGENTS.md`, `INDEX.md`, the review orchestrator's "The template files" and "The round", the teach-back playbook, and decision 0024. Code read: `wslib/dispatch.py` (`dispatch`, `_start`, `_run`, `replied`), `wslib/teachback.py`, both `teach-back-*.txt` templates, the template list in the diff of `tests/test_dispatch.py`, and the test names in `tests/test_teach_back.py`.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the sentence agrees with the review orchestrator, which says only the person's command sends the two, and that a session an agent starts from one never counts. `ws.py teach-back` starts both sessions through `dispatch`, so the rest of the paragraph holds for them: a clean worktree at the tip, the tier's model and effort, and no edit tools, since neither template writes a record. Verified, read.
- step: the sentence asks no step of an agent, and names who sends the two briefs. Verified, read.
- trigger: the purpose line, the **In short** line and the heading are unchanged. Verified, read.
- enforcement: a session counts only when a mark names it, `ws.py teach-back` alone writes a mark, and the guards refuse an agent's write to the mark's store. `test_a_session_ws_py_dispatch_started_by_hand_reads_none` is there for the rest. Verified, read: the code, and the test's name. Inferred: the test passes; not run.
- placement: the page names the briefs, and leaves how each is sent to the pages that own them. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M4`. Verified, read.
