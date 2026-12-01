---
kind: record
last-reviewed: 2026-12-01
covers: docs/playbooks/review-orchestrator.md
reviewed-at: 98ca473, with the uncommitted change of the m4/loop-fix author
---

# Instruction review: docs/playbooks/review-orchestrator.md

This records the instruction review of the m4/loop-fix change to the review orchestrator, for its author and whoever works down it.

**In short:** 2 findings, none blocking: 2 contradiction.

## Scope

In scope: the uncommitted diff against 98ca473 to this page. That is step 7's rule for a complete reply, item 4 of "The round", the rule for a complete dimension under "Collecting", and the closing lines of the dispatch, advisory and re-check templates, judged with their files in `wslib/templates/`. The rest of the page was read for lines the change makes stale, the rest of "The round" and "What exists today and what is planned" among them.

Code read in the worktree: `wslib/collect.py` (`BLOCK`, `COUNT`, `last_block`, `closing_lines`, `judge`, `_judge_recheck`), `wslib/dispatch.py` (`replied`, the outcome set from it, `_start`), `wslib/dispatch_template.py` (`closing`, `closed`), `wslib/runner.py` (`command_session`), every file in `wslib/templates/`. Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/architecture-review.md`, `docs/playbooks/reuse-checklist.md`, `docs/orchestration.md`.

Run: `collect.judge` on sample replies: the template's order, the closing lines in another order, a note after the last line, a `Findings:` line given twice, 13 note lines after the last closing line, a reuse reply, and a re-check reply with and without `Re-check complete`. `python3 ws.py check`, exit 0 with one unrelated `eval_record` warning, so `dispatch_templates` passes; the four test modules of the change, 210 tests, OK. Verified.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "The round", item 5 | Not blocking. Item 5 says the round "retries once each reply with no closing line". Step 7 says only a `no-closed-report` reply gets the retry, and the dispatch records that outcome whenever `collect.judge` refuses the reply. That covers a reply that has every closing line but gives `Findings:` twice in its last 12 lines, which this change now names, or whose count differs from its table. So an orchestrator reading item 5 expects no retry for such a reply, and the round starts one. Verified, run: `judge` on a reply with `Findings: 1` twice returns not complete, "gives the closing line 'Findings:' 2 times"; `replied` in `wslib/dispatch.py` returns `judge`'s verdict and the outcome becomes `no-closed-report`. | fixed: item 5 now says the round retries each reply the rule under "Collecting" refuses, such as one with no closing line or a count that differs from its table. Verified, read. |
| 2 | contradiction | "Collecting", the paragraph on when a dimension is complete | Not blocking. The changed paragraph ends "A re-check is complete when its reply gives each row it was sent one line, `confirmed` or `reopened`." The collector also needs the re-check's closing line, `Re-check complete`, once among the reply's last 12 lines that hold text, before it reads any verdict. The re-check template on this page now asks for that line last, but the rule that judges it does not mention it. Verified, run: `judge` on a re-check reply with a `confirmed` line for its one row and no closing line returns not complete, "lacks the closing line 'Re-check complete' in its last 12 lines"; with the line it returns complete. | fixed: the paragraph now says a re-check is complete only when its reply also holds `Re-check complete` by the same rule. Verified, read. |

## Checked with no finding

- step: step 7's new rule matches `judge`. Each closing line must start a line among the last 12 that hold text, once, in any order, with a note between or after them allowed. The count is read from that block's `Findings:` line. Verified, run: the template's order and another order both close, a note after the last line closes, 13 note lines after it do not. The three templates printed here match their files, and each closing text they ask for is one `closing` returns: `Findings:` and `Dimension complete: <dimension>`, with architecture's two lines or `Reuse: searched` between them by the `owes` header lines. Verified, read and run through `dispatch_templates`.
- step: item 4 of "The round" holds. With `WS_DISPATCH` set, `command_session` runs no session-start hook, so no handoff note, CI notice, stale page or stale pin reaches a reviewer. Verified, read, and `test_a_dispatched_session_hears_nothing_of_a_red_main_and_asks_gh_nothing` passes.
- trigger: the **In short** line and "When it runs, and which page wins" are unchanged and still route a code review here and a guidance change to the instruction review. Verified, read.
- enforcement: the new rule that a closing line given twice does not count is held by `test_a_closing_line_given_twice_in_the_last_block_does_not_close`; the rules table's tags are unchanged and the `dispatch_templates` row still names the check that holds the printed templates. Verified, run.
- placement: the closing-line rule is stated in step 7 for a review by hand and under "Collecting" for the collector, as before the change; the template text stays in its file and is printed here as the rule requires. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M6`. Verified, read.
