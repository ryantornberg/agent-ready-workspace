---
kind: record
last-reviewed: 2026-12-01
covers: docs/playbooks/reuse-checklist.md
reviewed-at: 5027c78, with the uncommitted change of the m4/loop-fix author
---

# Instruction review: docs/playbooks/reuse-checklist.md

This records the instruction review of the m4/loop-fix change to the reuse checklist, for its author and whoever works down it.

**In short:** 1 finding, none blocking: 1 contradiction.

## Scope

In scope: the uncommitted diff against 5027c78 to this page. It changes two places so a reviewer the review orchestrator dispatched ends its reply with the advisory template's `Findings: N` line, then the `Reuse: searched` line, then the `Dimension complete:` line: the second bullet of "When it runs", and step 4 of the reviewer's steps. The rest of the page was read for lines the change makes stale: the **In short** line, the reviewer's steps 1 to 7 and "Rules".

Code read at the tip: `wslib/templates/advisory-dimension.txt` with its header (`closes: Findings: | Dimension complete: <dimension>`, `owes reuse: Reuse: searched`), `wslib/dispatch_template.py` (`closing`, `closing_lines`, `Template.unclosed`, `last_block`), `wslib/dispatch.py` (`replied`), `wslib/collect.py` (`REVIEWED`, `finding_rows`, `judge`). Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/review-orchestrator.md` ("The advisory template", "Collecting").

Run: `collect.judge` on advisory reuse replies with the template's table: in this page's order (complete); with `Reuse:` before `Findings:` (complete); with no `Findings:` line (refused); with no `Reuse: searched` line (refused). Then with this page's own table, `| # | Pattern | Finding | Evidence |`, holding one row: with `Findings: 1` it is refused, "its reply counts 1 findings and its table holds 0"; with `Findings: 0` it is complete with no rows. `python3 ws.py check`, exit 0 with one unrelated `eval_record` warning. Verified.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "The reviewer's steps", step 4 | Not blocking. Step 4 now spells out the dispatched reviewer's closing lines, but still tells every reviewer to reply with its own table, whose columns are #, Pattern, Finding and Evidence, with no exception for a dispatched one. The advisory template, and "When it runs", ask a dispatched reviewer for the template's table, whose columns are #, Severity, Kind, Where, Finding and Evidence. The template's guide sends the reviewer to "steps 2 to 4 of the reviewer's steps", not to "When it runs", so step 4 is the text it follows. The collector reads only a table whose header names Severity: a reply in step 4's table with `Findings: 1` is judged not complete and costs the dimension its retry, and one with `Findings: 0` is judged complete with its findings lost. The new phrase "giving the number of rows" does not say which table. Verified, run, as under Scope. That the template's own table wins in practice, since it reaches the reviewer word for word, is inferred. | fixed: step 4 now tells a dispatched reviewer to reply in its template's table, `| # | Severity | Kind | Where | Finding | Evidence |`, with the pattern at the start of each Finding cell, and the `Findings: N` line counts the rows of that table. Verified, read. |

## Checked with no finding

- step: the order step 4 and "When it runs" now give, `Findings: N`, then `Reuse: searched`, then `Dimension complete: reuse`, is the order the advisory template asks for, and `judge` accepts it. The judge accepts any order within the last 12 lines, so a reviewer that follows either the page or the template closes the reply. Step 5's "If it lacks the closing line" reads for a reuse review asked for alone, which step 1 dispatches by hand, not through a template. Verified, run.
- trigger: the purpose line, the **In short** line and "When it runs" still route a reuse search before new logic, and a reuse review asked for alone, here. Verified, read.
- enforcement: the closing lines of a dispatched reply are held by `collect.judge` through the template's `closes` and `owes reuse` header lines; the page states no new must about them. Its rules table is unchanged and its `handoff_tier` tag still holds. Verified, read.
- placement: the dispatched reply's shape is the advisory template's; the page names its lines and points to that template, as the architecture review page does for its own. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M6`. Verified, read.
