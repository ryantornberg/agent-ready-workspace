---
kind: record
last-reviewed: 2026-11-28
covers: docs/playbooks/instruction-review.md
reviewed-at: 0426275, with the uncommitted change of the L1 builder
---

# Instruction review: docs/playbooks/instruction-review.md

This records the instruction review of M4 slice L1's change to the instruction review playbook, for its author and whoever works down it.

**In short:** 5 findings, none blocking: 4 step, 1 enforcement.

## Scope

In scope: the staged diff against 0426275 to this page: step 2, which now starts the review with `python3 ws.py dispatch instruction-review`; step 7's re-check through `instruction-recheck`; the new sections "The template" and "The re-check template"; and the Rules row on the fresh session, now tagged with a `dispatch_templates` case. The rest of the page was read for how the new text fits it.

Read beside it, as staged: `AGENTS.md`; `INDEX.md`; `docs/playbooks/review-orchestrator.md`, with its new "The template files" and "The round"; `docs/orchestration.md`; `docs/records/instruction-reviews/README.md`. Sources: the plan `docs/plans/m4-fail-closed-guards-review-loop-and-evals.md`, section "### L1: Dispatch", criteria 32 to 34, "Review session budgets" and "Names this plan fixes". Code read as staged: `wslib/dispatch.py`, the `dispatch` parser in `wslib/runner.py`, `wslib/templates/instruction-review.txt` and `instruction-recheck.txt`, and `parts/dispatch_templates.py` with its cases.

Run: `python3 ws.py check --staged` exited 0, so both printed templates equal their files, and no stored eval record hashes this page. The page is not on the `review_index` check's `required` list. Verified. A probe dispatched `instruction-review` end to end in a throwaway repository with the test suite's stand-in agent, outside this worktree.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | Steps, steps 1 and 2 | Not blocking. Step 1 says to finish the change, and step 2 says the session gets "the changed pages as you left them, the diff from the base commit". The dispatch makes the session's folder a worktree at the commit checked out, and copies in only `<pages>`. The rest of an uncommitted change, such as the code a page describes, is absent from the folder and from `.dispatch/change.diff`. So are the author's edits to a file read beside the pages that is not itself in `<pages>`. A reviewer then checks "a stated enforcement that is false" against the old code: for this slice, a dispatched reviewer would not see `parts/dispatch_templates.py`. The page should say that the code goes in a commit first, or that the review sees only the pages. Verified: a probe staged a change to `calc.py` and a page, dispatched the review, and the session's folder and diff held the committed `calc.py` only. | fixed: step 2 says the folder holds the commit checked out and the copied pages only, so the code a page describes is committed first. |
| 2 | step | Steps, step 3 | Not blocking. "Where a page has a `## References` heading, the reviewer opens each source." A dispatched reviewer has Read, Grep, Glob, Write and Edit; Bash, WebFetch and WebSearch are denied. A source on the web cannot be opened. `docs/reader-standard.md`, `docs/playbooks/debugging.md` and `docs/playbooks/red-team-review.md` have a References section, and two of their source lines are links to the web. The page gives no fallback, such as marking that source inferred. Verified: `ClaudeCode.READ`, `WRITE` and `DENY` in `wslib/dispatch.py`; a search for the heading under `docs/`. | fixed: step 2 says a dispatched reviewer has no web access and marks a web source inferred, not opened. |
| 3 | step | Steps, step 7 | Not blocking. The re-check runs "at the worker tier or the driver tier", with no rule for choosing and no default. The review orchestrator's re-check has one: the driver tier when the range changes a gate. The command as quoted, `python3 ws.py dispatch instruction-recheck`, also leaves out `--tier`, which the parser requires. Verified: the template's `Tier: <tier>` line; `required=True` on `--tier` in `wslib/runner.py`. | fixed: step 7 gives `--tier TIER` and the rule: driver when the commit changes a gate, else worker, linked to orchestration. |
| 4 | step | Steps, steps 5 and 6 | Not blocking. Every dispatch also writes a dispatch record, a JSON file under `docs/records/reviews/dispatches/<branch>/`, which the edit ledger holds. Steps 5 and 6 say to index and commit the review record, and say nothing of the dispatch record: whether to stage it, and that it is how the plan counts the review toward the milestone's total. An author following the page leaves it untracked. Verified: `_start` and `_write` in `wslib/dispatch.py` write it on every dispatch. | fixed: step 2 says to commit the dispatch record with the review's record in step 6. |
| 5 | enforcement | Rules, the row "A fresh session at the driver tier runs the review" | Not blocking. The row is now tagged `dispatch_templates#a page whose printed template differs from its file fails`. That case shows that this page prints the template file word for word. It does not show that the review was run by a fresh session, or through `ws.py dispatch` at all: `review_trailer` accepts any record the commit adds, however it was written. The tag holds the row's last clause, not its rule. Verified: the cases in `parts/dispatch_templates.cases.json`; this page's "Where it is checked". | fixed: the row is split; the fresh-session rule is `prose`, and the tag holds only the row that says the page prints the file word for word. |

## Checked with no finding

- contradiction: the two printed templates equal their files, and step 2's inputs match the template's placeholders: `pages`, `record paths`, `base commit` and `date`. "It may write only the records it is given, and the dispatch copies them back" matches the code: a closed session that changed any other path is refused, and nothing is copied. The re-check template carries the records and writes only them. Nothing on the page contradicts the orchestrator's "counts toward the milestone's total, not the cap"; both templates are `cap: no`. Verified, read and `python3 ws.py check --staged`.
- trigger: the purpose line, the In short line, "When it runs" and INDEX.md's row are unchanged and still fit. Verified, read.
- placement: the two templates sit on the page that runs the review, as the orchestrator's "The template files" lists them. Verified, read.
- eval-case: the page is `proof: unproven` with `prove-by: M4`. Verified.
