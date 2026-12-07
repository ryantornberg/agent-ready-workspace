---
kind: record
last-reviewed: 2026-12-05
covers: docs/procedure-endings.md
reviewed-at: 3387c05, with the uncommitted change of the M4 slice L7 author
---

# Instruction review: docs/procedure-endings.md

This records the instruction review of M4 slice L7's change to procedure endings, for its author and whoever works down it.

**In short:** 3 findings, none blocking: 3 contradiction.

## Scope

In scope: the uncommitted diff against cec5308 to this page. It adds a sentence to the **In short** line, a clause to "Where the commit goes", the subsection "A record about a branch", an exception in the push table's row for pages off main and in the first bullet of "Off main", and two rows in "Rules". The rest of the page was read for lines the change makes stale: "The order", "The commit", "The push", "Off main", "When main has moved" and "Rules".

Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/review-orchestrator.md` (step 10, "The round", "The mark"), `docs/templates/fix-record.md`, `docs/playbooks/handoff.md`, `docs/records/README.md`, `docs/orchestration.md` "Fresh context for critics", the `review_trailer` entry in `workspace.json`, and slice L7 of `docs/plans/m4-fail-closed-guards-review-loop-and-evals.md`.

This session had no shell, so nothing was run. Each verified mark rests on reading the files named.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "A record about a branch", its opening paragraph and first bullet | Not blocking. The section names "a review's records and its mark" among the records about a branch other than main, and says to commit each on that branch. It labels no exception for a review of someone else's pull request. That pull request's branch is also a branch other than main, yet the review orchestrator's step 10 says "nothing is committed in this repository" there, and "The round" says to leave the dispatch folder uncommitted and name it in the report. No working copy has that branch checked out either: the review reads it in a detached review worktree, so "in the working copy that has the branch checked out" names no place. Limit the section to your own branch, or label the review of someone else's pull request as the exception. Verified, read: review orchestrator step 10 and "The round". That the orchestrator's own words would win for an agent holding both pages is inferred. | fixed: the section now covers your own branch, and labels the review of someone else's pull request as committing nothing, linking the review orchestrator's step 10. |
| 2 | contradiction | "A record about a branch", against "Off main" and the push table | Not blocking. "A branch other than main" takes in a worktree's branch made for pages alone, which "Off main" counts as not off main and whose commits reach main by `git push origin HEAD:main`, with no pull request. A record about that branch's work, such as a kept handoff note, which handoff's "A kept note" sends to this section, is told never to reach main ahead of the branch and that it "reaches main with the branch's pull request". There is no pull request, so the rule gives such a record no route to main. Say that a worktree's branch made for pages is main's for this rule, or name the route. Verified, read: "Off main" first paragraph, the push table's row for a worktree, handoff's "A kept note" third bullet. That such a note would be left off main is inferred. | fixed: the section says a worktree's branch made for pages alone counts as main, so a record about its work is a change of pages only. |
| 3 | contradiction | The **In short** line | Not blocking. It still says "off main, push nothing for pages" with no exception, while the push table's first row, the first bullet of "Off main" and the rules row now carry one: a record whose procedure pushes it, such as the review's records and mark or a fix record, goes to the branch. The exception is labelled in the body and not in the summary a reader may stop at. Add the exception to the line, or word it as "push only what this page says". Verified, read. | fixed: the In short line now says "push nothing for pages but the records this page names". |

## Checked with no finding

- step: each new instruction names where and when to act: commit in the working copy that has the branch checked out, and push as the writing procedure says. The anchors it links exist: `playbooks/review-orchestrator.md#the-mark`, `templates/fix-record.md`, and its own `#a-record-about-a-branch`. Its record-only paths agree with `review mark`'s list, `docs/records/`, `docs/plans/` and `evals/runs/`, and with `review status`'s `reviewed` answer for commits that change only record paths. Verified, read.
- trigger: the purpose line is unchanged, the **In short** line names the new rule, and INDEX.md's row "How a procedure ends; commit, push, the question-log entry and the report" still routes here. Verified, read.
- enforcement: both new rules rows are tagged `prose`, which is true: no part named on the page holds which branch a record is committed on. The existing tags are unchanged. Verified, read.
- placement: this is the page the instruction review names as the owner of commit and push rules, and the new section lists the records it covers and links their procedures instead of restating their steps. Verified, read.
- eval-case: the page is a reference page with no proof mark. The behavior it adds is asked of an agent by handoff (unproven, `prove-by: M6`) and the review orchestrator (unproven, `prove-by: M6`); the fix record's commit on the fix's branch was asked before cec5308, as the diff's removed line on the fix record template shows. Verified, read.
