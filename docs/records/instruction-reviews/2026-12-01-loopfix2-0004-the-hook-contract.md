---
kind: record
last-reviewed: 2026-12-01
covers: docs/decisions/0004-the-hook-contract.md
reviewed-at: 5027c78, with the uncommitted change of the m4/loop-fix author
---

# Instruction review: docs/decisions/0004-the-hook-contract.md

This records the second instruction review of the m4/loop-fix change to the hook contract decision, for its author and whoever works down it.

**In short:** no findings.

## Scope

In scope: the uncommitted diff against 5027c78 to this page, one new amendment dated 2026-12-01. It says a session that `ws.py dispatch` starts, with `WS_DISPATCH` set, runs no session-start hook and gathers no session-start facts, where before it skipped only the hooks that read `"handoffs"`. The rest of the page was read for lines the change makes stale: "What a part may read" with its list of session needs, "Session events", the C5b amendment and "What it gave up".

Code read at the tip: `wslib/runner.py` (`command_session`, `session_facts`, `command_after_edit`, the module docstring on `WS_DISPATCH`), `wslib/dispatch.py` (its docstring and where it sets `WS_DISPATCH`), `wslib/lease.py` (`fast_forward`), the session parts `fast_forward`, `ci_notice`, `stale_pages`, `stale_pins` and `handoff_loader`, the manifest's parts, `tests/hook_cases.py` and its session cases, and commit 98ca473, which made the code change. Pages read beside it: `AGENTS.md`, `INDEX.md`, `README.md`.

Run: `python3 -m unittest tests.test_dispatch.CleanStartTests tests.test_session_notices tests.test_review_collect`, 133 tests, OK. `python3 ws.py check`, exit 0 with one unrelated `eval_record` warning on `docs/playbooks/fix-a-bug.md`. Verified.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: each claim of the amendment holds against the code. `command_session` sets `hooks = []` when `WS_DISPATCH` is set and the event is `session-start`, and `session_facts` works out only the needs its hooks declare, so no fact is gathered, `gh` included (`test_a_dispatched_session_hears_nothing_of_a_red_main_and_asks_gh_nothing`). Before 98ca473 the runner dropped only the hooks whose `NEEDS` hold `"handoffs"`. `lease.fast_forward` returns nothing for a working copy that is not the main one, and a dispatch runs in a worktree of its own. "Session hooks only remind" agrees with "Session events", which requires `MODE = "remind"`. "Session-end hooks still run in it" is held by `test_session_end_hooks_still_run_in_a_dispatched_session`; no part in the manifest runs at session end today, and the session-end lease release is the runner's own, not a hook's, so the sentence is true but describes nothing that runs now. No other line of the page described the old handoff-only skip, so none is stale. Verified, read and run.
- step: the amendment asks no action of an agent. Verified, read.
- trigger: the page's purpose and **In short** lines are unchanged and still describe the hook contract. Verified, read.
- enforcement: the amendment states behavior, not a rule; it is held by `tests/test_dispatch.py` `CleanStartTests` and `tests/test_session_notices.py`, both run above. `tests/hook_cases.py` has no session-start case with `WS_DISPATCH` set, so the wiring path is not exercised end to end; the unit tests call the runner directly. Verified, read and run.
- placement: a change to what the runner gathers for a hook event belongs in this record as a dated amendment, as the C5b and L3 amendments do; the README's rows carry the reader-facing half. Verified, read.
- eval-case: the change asks no new behavior of an agent. Verified, read.
