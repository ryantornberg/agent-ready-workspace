---
kind: record
last-reviewed: 2026-12-01
covers: docs/playbooks/instruction-review.md
reviewed-at: 98ca473, with the uncommitted change of the m4/loop-fix author
---

# Instruction review: docs/playbooks/instruction-review.md

This records the instruction review of the m4/loop-fix change to the instruction review playbook, for its author and whoever works down it.

**In short:** 0 findings.

## Scope

In scope: the uncommitted diff against 98ca473 to this page, which moves the closing line of the review template and the re-check template onto a line of its own, with "write nothing after it", judged with `wslib/templates/instruction-review.txt` and `wslib/templates/instruction-recheck.txt`. The rest of the page was read for lines the change, or 98ca473's change to what a dispatched session hears at its start, makes stale: step 2's account of what the reviewer gets among them.

Code read in the worktree: both template files with their headers, `wslib/dispatch_template.py` (`closing`, `closed`), `wslib/dispatch.py` (`replied`, `_start`), `wslib/collect.py` (`REVIEWED`), `wslib/runner.py` (`command_session`). Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/orchestration.md`, `docs/playbooks/review-orchestrator.md`.

Run: `Template.closed` on an instruction review reply with a note after its closing line; `python3 ws.py check`, exit 0 with one unrelated `eval_record` warning, so `dispatch_templates` passes; the four test modules of the change, 210 tests, OK. Verified.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the new wording agrees with how the dispatch judges these replies. Neither template is in `collect.REVIEWED`, so `replied` uses `Template.closed`, which looks for each closing text on the reply's last lines, one line per text. One line, `Instruction review complete` or `Re-check complete`, last, with nothing after it, is what the templates now ask. A reply with a note after the line is judged not closed. Verified, run. Step 2's "It gets nothing else" now holds for session-start notices too, since 98ca473 runs no session-start hook in a dispatched session. Verified, read.
- step: both printed templates match their files word for word, and each placeholder they use is declared in the file's header. Verified, run through `dispatch_templates`.
- trigger: the purpose line, the **In short** line and "When it runs" are unchanged. Verified, read.
- enforcement: the rules table's row that the page prints each template word for word names `dispatch_templates`, which passes on the new text. Verified, run.
- placement: the template text lives in its file and is printed under "The template" and "The re-check template", as the rule requires. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M4`. Verified, read.
