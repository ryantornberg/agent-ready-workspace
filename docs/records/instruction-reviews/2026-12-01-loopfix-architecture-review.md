---
kind: record
last-reviewed: 2026-12-01
covers: docs/playbooks/architecture-review.md
reviewed-at: 98ca473, with the uncommitted change of the m4/loop-fix author
---

# Instruction review: docs/playbooks/architecture-review.md

This records the instruction review of the m4/loop-fix change to the architecture review playbook, for its author and whoever works down it.

**In short:** 1 finding, none blocking: 1 contradiction.

## Scope

In scope: the uncommitted diff against 98ca473 to this page, which adds to the template's last line that the reply ends with its two closing lines and nothing after them, judged with `wslib/templates/architecture-review.txt`. The rest of the page was read for lines the change, or the new order of closing lines in the review dimension template, makes stale: "When it runs", steps 4 and 5, and "The reply" among them.

Code read in the worktree: `wslib/templates/architecture-review.txt` and `wslib/templates/review-dimension.txt` with their headers, `wslib/dispatch_template.py` (`closing`, `closed`), `wslib/dispatch.py` (`replied`), `wslib/collect.py` (`closing_lines`, `judge`). Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/review-orchestrator.md`.

Run: `Template.closed` on a standalone reply ending with the two lines, and with a note after them; `collect.judge` on an architecture dimension reply in the template's order, in this page's order with a `Findings:` line, and in this page's order without one. `python3 ws.py check`, exit 0 with one unrelated `eval_record` warning; the four test modules of the change, 210 tests, OK. Verified.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "When it runs", first bullet, and "The reply" | Not blocking. For a reviewer the orchestrator dispatched, "The reply" says the findings table, then the two closing lines, "and nothing else", except the template's `Dimension complete:` line after them; the first bullet of "When it runs" gives the same order. The review dimension template, which this change makes explicit, asks for a `Findings: N` line after the table and before the two lines, with `Dimension complete:` last. A reviewer following this page as its guide gives no `Findings:` line, and the collector judges that reply not complete, which costs the dimension its one retry. The template reaches the reviewer word for word and names the line, so in practice it likely wins. Verified, run: `judge` on table, `Invariants checked:`, `Big picture:`, `Dimension complete: architecture` returns "lacks the closing line 'Findings:'"; with a `Findings: 1` line anywhere in the last block it returns complete. That the template wins in practice is inferred. | fixed: "When it runs" and "The reply" now put the template's `Findings: N` line after the table and before the two closing lines in a dispatched reply. Verified, read. |

## Checked with no finding

- step: the new template line agrees with how a standalone review is judged. `architecture-review` is not in `collect.REVIEWED`, so `replied` uses `Template.closed`, which needs `Invariants checked:` and `Big picture:` on the reply's last two lines that hold text. A note after them fails it. Step 5's "Check that it ends with both closing lines" and "The reply"'s shape match that. Verified, run.
- trigger: the purpose line, the **In short** line and "When it runs" still route a diff of code here and a plan to red team review. The **In short** line's "ends with two fixed lines" is true of a review asked for alone; the dispatched case is finding 1. Verified, read.
- enforcement: the printed template matches its file, as `dispatch_templates` holds. The rule that the review is complete only with both closing lines is tagged `prose`, though `Template.closed` and `judge` both apply it; that understates the enforcement and does not mislead an agent. Verified, read and run.
- placement: the template text lives in its file and is printed under "The template"; the reply's shape stays under "The reply". Verified, read.
- eval-case: the page is marked unproven with `prove-by: M6`. Verified, read.
