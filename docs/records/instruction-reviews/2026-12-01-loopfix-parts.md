---
kind: record
last-reviewed: 2026-12-01
covers: docs/parts.md
reviewed-at: 98ca473, with the uncommitted change of the m4/loop-fix author
---

# Instruction review: docs/parts.md

This records the instruction review of the m4/loop-fix change to the parts page, for its author and whoever works down it.

**In short:** 1 finding, none blocking: 1 contradiction.

## Scope

In scope: the uncommitted diff against 98ca473 to this page, which rewrites the timing paragraph of "The hook case runner" and adds the `gh pr create` row to its budget table. The rest of the page was read for lines that this change, or the code commits 9365c0a and 98ca473 under it, make stale: the events table and the table of facts under "A hook", and the session-start rows of "The parts here" among them.

Code read in the worktree: `tests/hook_cases.py` (`BUDGETS`, `ROWS`, `held`, `budget_verdict`, the summary line of `main`), `tests/test_hook_cases.py` at 9365c0a, `wslib/runner.py` (`command_session`, `command_after_edit`), `parts/*.py` for each `EVENT = "session-start"`, `.github/workflows/ci.yml` (the OS matrix and the `hook_cases.py` step). Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/machine-self-check.md`.

Run: `python3 ws.py check`, exit 0 with one unrelated `eval_record` warning; `python3 -m unittest -b tests.test_review_collect tests.test_session_notices tests.test_hook_cases tests.test_dispatch`, 210 tests, OK. Verified.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "A hook", the events table and the table of facts | Not blocking. The events table says `session-start` fires "When an agent session opens", and the facts table says the `fast_forward` fact brings the main working copy up to `origin/main`. Since 98ca473, a session that `ws.py dispatch` starts, with `WS_DISPATCH` set, runs no session-start hook at all, so none of `ci_notice`, `fast_forward`, `handoff_loader`, `stale_pages` or `stale_pins` runs and no fact is gathered for them. The page states no such exception, so a part author adding a session-start hook does not learn that a dispatched critic never sees it. Verified, read: `command_session` in `wslib/runner.py` sets `hooks = []` when `WS_DISPATCH` is set and the event is `session-start`; the five parts above are every part whose `EVENT` is `session-start`; `test_no_session_start_hook_runs_in_a_dispatched_session` passes. | fixed: the events table's `session-start` row now says a session `ws.py dispatch` started runs no session-start hook and gathers none of their facts. Verified, read. |

## Checked with no finding

- step: each claim of the rewritten timing paragraph holds. The three rows are `git push`, `gh write` and `pr create` in `ROWS`, each with a 0.2-second budget in `BUDGETS`; `held` is true on Linux alone, so `budget_verdict` returns `over` there and `report` on macOS and Windows; CI runs `tests/hook_cases.py` on Ubuntu, macOS and Windows. The budget table matches `BUDGETS`, the before-tool row covering `before-handoff`. `python3 tests/hook_cases.py` exists and its tests pass. Verified, read and run. The figure "about twice as slow as a laptop" rests on one CI run, 209 ms against about 105 ms, as 9365c0a's message gives it. Inferred.
- trigger: the page's **In short** line is about what a part is and is unchanged; INDEX.md's row for "How long a hook takes" still routes to "The hook case runner". Verified, read.
- enforcement: the page has no rules table, and the new paragraph adds no must or never. The Linux-only failure is held by `test_a_before_tool_hook_and_the_three_rows_fail_over_200_milliseconds_on_linux` and `test_macos_and_windows_report_and_do_not_fail`. Verified, run.
- placement: the timing rule and its cost sit on the one page that documents the runner, and `tests/hook_cases.py` points back to it; no other guidance page states the budget rule. Verified, read. A side note outside this page: `docs/machine-self-check.md` step 6 passes on a last line that reads `<n> of <n> cases pass`, while on macOS that line now ends with `; macOS: times are reported, not held to the budget`. Verified, read in `main`.
- eval-case: the page is marked unproven with `prove-by: M4`, and a how-to asks no new behavior of an agent here. Verified, read.
