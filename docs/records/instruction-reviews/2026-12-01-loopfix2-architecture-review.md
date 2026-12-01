---
kind: record
last-reviewed: 2026-12-01
covers: docs/playbooks/architecture-review.md
reviewed-at: 5027c78, with the uncommitted change of the m4/loop-fix author
---

# Instruction review: docs/playbooks/architecture-review.md

This records the second instruction review of the m4/loop-fix change to the architecture review playbook, for its author and whoever works down it.

**In short:** 1 finding, none blocking: 1 enforcement.

## Scope

In scope: the uncommitted diff against 5027c78 to this page, which rewrites step 5 so the author checks that both closing lines stand among the reply's last 12 lines that hold text, each once, "as the dispatch judges it", in place of checking that the reply ends with them. The rest of the page was read for lines the change makes stale: the **In short** line, "When it runs", steps 3, 4 and 9, the stop line, "The template", "The reply" and "Rules".

Code read at the tip: `wslib/templates/architecture-review.txt` and `wslib/templates/review-dimension.txt` with their headers, `wslib/dispatch_template.py` (`last_block`, `closing_lines`, `Template.unclosed`, `closed`), `wslib/dispatch.py` (`replied`), `wslib/collect.py` (`REVIEWED`, `finding_rows`, `judge`). Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/review-orchestrator.md`.

Run: `Template.closed` and `Template.unclosed` on standalone architecture replies: both lines last (closed); a note after them (closed); the two lines in reverse order (closed); `Invariants checked:` twice (refused, "given 2 times"); `Invariants checked:` above the last 12 lines (refused, "lacks"). `python3 -m unittest tests.test_review_collect`, inside a run of 133 tests, OK. `python3 ws.py check`, exit 0 with one unrelated `eval_record` warning. Verified.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | enforcement | "Rules", the row "The review is complete only when the reply holds both closing lines" | Not blocking. The row is tagged `prose`, and step 5 now says the check is made "as the dispatch judges it". The dispatch does judge it: `dispatch.replied` calls `Template.closed` for this template, records a reply without both lines as not closed and allows its one retry, and `tests/test_dispatch.py` holds it in `test_the_standalone_architecture_review_owes_both_lines` and `test_an_architecture_reply_without_both_closing_lines_is_not_closed_and_gets_its_retry`. The tag understates the enforcement the page itself now names; it does not send an agent wrong. Verified, read and run. | fixed: the row now names what holds it, `Template.closed` in `python3 ws.py dispatch` and the two tests in `tests/test_dispatch.py`. Its tag stays `prose`, since the `rules` check takes only `part#case`, `eval:case` or `prose`, and a test is none of them; the review orchestrator's row on `ws.py review mark` names its tests the same way. Verified, read: `parts/rules.py`'s module text. |

## Checked with no finding

- contradiction: step 5's new rule matches the code. `architecture-review` is not in `collect.REVIEWED`, so `replied` uses `Template.closed`, which is `unclosed`: each closing text once among `last_block`, the last 12 lines that hold text, in any order. "The reply" and the template still tell the reviewer to write nothing after the two lines; that is the writer's rule and step 5 the reader's tolerance, so they do not conflict. The **In short** line's "ends with two fixed lines" and the stop line's "two reviewers in a row miss a closing line" still hold. Verified, run.
- step: step 5 names no command; its retry is the same `ws.py dispatch architecture-review` command step 3 runs, which allows one retry after a reply with no closed report. Step 5 does not repeat the dispatch's rule that a label such as `Big picture:` needs text after it; it defers to the dispatch for that, so an agent is not misled. Verified, read.
- trigger: the purpose line, the **In short** line and "When it runs" are unchanged and route as before. Verified, read.
- placement: the reading rule sits in the step that reads the reply; the full rule for a dispatched dimension stays on the review orchestrator's page under "Collecting". Verified, read.
- eval-case: the page is marked unproven with `prove-by: M6`. Verified, read.
