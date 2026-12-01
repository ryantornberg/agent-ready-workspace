---
kind: record
last-reviewed: 2026-12-01
covers: README.md
reviewed-at: 5027c78, with the uncommitted change of the m4/loop-fix author
---

# Instruction review: README.md

This records the second instruction review of the m4/loop-fix change to the README, for its author and whoever works down it.

**In short:** 1 finding, none blocking: 1 contradiction.

## Scope

In scope: the uncommitted diff against 5027c78 to this page. It adds to two rows of the rules table, the `fast_forward` row and the `ci_notice` row, that a session `ws.py dispatch` starts runs no session-start hook, so the row does not apply to it. The rest of the page was read for lines the change makes stale: every other session-start row of the rules table, the review rows that name closing lines, and the limits on dispatch, the collector and session hooks.

Code read at the tip: `wslib/runner.py` (`command_session`, `session_facts`), `wslib/dispatch.py` (where it sets `WS_DISPATCH`), `wslib/lease.py` (`fast_forward`), the session parts and the manifest, `wslib/collect.py` (`judge`), `wslib/dispatch_template.py` (`Template.unclosed`, `closed`, `last_block`), `tests/hook_cases.py` and its session cases. Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/decisions/0004-the-hook-contract.md`.

Run: `python3 -m unittest tests.test_dispatch.CleanStartTests tests.test_session_notices tests.test_review_collect`, 133 tests, OK. `python3 ws.py check`, exit 0 with one unrelated `eval_record` warning. Verified.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | The rules table: the `stale_pages` and `stale_pins` row, and the `handoff_loader` row | Not blocking. The change labels the dispatch exception on the `fast_forward` and `ci_notice` rows only. Two other session-start rows still state their rule for every session with no exception: "A session is told, when it starts, which pages are past their review date and which pinned repositories are behind", and "A session that starts in a working copy with one pending handoff note is shown it". The runner drops every session-start hook when `WS_DISPATCH` is set, these three hooks included, so a dispatched session is told neither. Labelling the exception on two rows and not the others reads as if it applies to those two alone. One sentence under the table, or the same clause on both rows, would cover all five. Verified, read: `command_session` sets `hooks = []` for a dispatched `session-start`, and `stale_pages`, `stale_pins` and `handoff_loader` each declare `EVENT = "session-start"`. | fixed: the `stale_pages` and `stale_pins` row and the `handoff_loader` row now say a session `ws.py dispatch` starts is told neither, or shown no note, since it runs no session-start hook. Verified, read. |

## Checked with no finding

- step: the added sentences ask no action of an agent, and every link in the page resolves, as `ws.py check` shows. Verified, run.
- trigger: the page's opening lines are unchanged. Verified, read.
- enforcement: the `ci_notice` row's evidence, `tests/test_session_notices.py`, holds the new sentence in `test_a_dispatched_session_hears_nothing_of_a_red_main_and_asks_gh_nothing`. The `fast_forward` row's exception is held by `tests/test_dispatch.py` `CleanStartTests`, with a stand-in hook rather than `fast_forward` itself; the row's hook is still the right tag for its rule. The review row on completion ("whose reply holds every closing line and a count equal to its findings") still matches `collect.judge` under the last-12-lines rule of 5027c78. Verified, read and run.
- placement: the exception sits on the rows it qualifies, in the README's rules table, where a reader looks for what a hook does. Verified, read.
- eval-case: the change asks no new behavior of an agent. Verified, read.
