---
kind: record
last-reviewed: 2026-12-01
covers: docs/orchestration.md
reviewed-at: 98ca473, with the uncommitted change of the m4/loop-fix author
---

# Instruction review: docs/orchestration.md

This records the instruction review of the m4/loop-fix change to the orchestration page, for its author and whoever works down it.

**In short:** 1 finding, none blocking: 1 contradiction.

## Scope

In scope: the uncommitted diff against 98ca473 to this page, which changes the sentence under "Fresh context for critics" on how a dispatched session starts, from "no handoff note" to "no session-start notice, such as a handoff note or a red CI run on main". The rest of the page was read for lines the change makes stale: the tier rules for a re-check and the rules table among them.

Code read in the worktree: `wslib/runner.py` (`command_session`, `command_after_edit`), `wslib/dispatch.py` (its module text, `ENVIRONMENT`, `_start`, `_run`, the Claude Code adapter's `--setting-sources project`), the `carries:` and `writes:` header lines of every file in `wslib/templates/`, `parts/*.py` for each `EVENT = "session-start"`. Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/review-orchestrator.md` ("The round"), `docs/playbooks/instruction-review.md` (step 2).

Run: `python3 ws.py check`, exit 0 with one unrelated `eval_record` warning; the four test modules of the change, 210 tests, OK, `test_no_session_start_hook_runs_in_a_dispatched_session` among them. Verified.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "Fresh context for critics", the paragraph on `ws.py dispatch` | Not blocking. The changed sentence says each dispatched session "starts in a clean worktree at the tip". The instruction review and its re-check do not: their templates' `carries: <pages>` line copies the author's uncommitted pages into that worktree, as step 2 of the instruction review says ("with the pages copied in as you left them"). The sentence states no exception for them, though the same sentence names one for the edit tools. A reader of this page alone would expect an instruction reviewer to read only committed pages. Verified, read: `_start` in `wslib/dispatch.py` collects the `carries` paths and refuses one that is not a file in the working copy; `instruction-review.txt` and `instruction-recheck.txt` carry `<pages>`. | fixed: the sentence now names the exception, that the instruction review and its re-check get the author's uncommitted pages copied in. Verified, read. |

## Checked with no finding

- step: the new clause holds. With `WS_DISPATCH` set, which every dispatch sets, `command_session` runs no session-start hook, so no handoff note and no CI notice reaches the session, nor a stale page or pin notice. Verified, read and run.
- trigger: the purpose line and the **In short** line are unchanged and still describe tiers and handoffs. Verified, read.
- enforcement: the sentence states a mechanism, not a must, and the rules table's row "A reviewer or red team works in a fresh session, without the author's conclusions" stays tagged `prose`, which is true: the dispatch makes it so, and no check judges it. Verified, read.
- placement: the detail of what a dispatched session lacks is one clause here with a link to "The round", which states it in full. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M4`. Verified, read.
