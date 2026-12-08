---
kind: record
last-reviewed: 2026-12-07
covers: docs/playbooks/red-team-review.md
reviewed-at: 5398e88, with the uncommitted change of the M4 slice L7 author
---

# Instruction review: docs/playbooks/red-team-review.md

This records the instruction review of M4 slice L7's second fix round to red team review, for its author and whoever works down it.

**In short:** 3 findings, none blocking: 1 contradiction, 1 step, 1 enforcement.

## Scope

In scope: the uncommitted diff against 5398e88 to this page, as `.dispatch/change.diff` holds it. It corrects the count of the outside check's placeholders from four to five in step 3, "What it is sent" and the template's intro. It adds the bullet "What you check before and after", which compares the author's working copy around the run, and moves the `ledger --add` sentence there from "Where it runs". It adds one row to "Rules". The rest of the page was read for lines the change makes stale.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/review-in-a-worktree.md`, `docs/procedure-endings.md`, `docs/orchestration.md`, `docs/glossary.md`'s rows on rule pages and worktrees, `.gitignore`, `wslib/templates/red-team-milestone.txt`, the refusal of a `shell: yes` template in `wslib/dispatch.py` and its test, `parts/edit_ledger.py`, `docs/records/defects.md`, `docs/records/reviews/findings/m4-l7/25bb36f72025.md`, and the earlier record `docs/records/instruction-reviews/2026-12-05-l7-fixes-red-team-review.md`.

The page's `## References` source, the UK Ministry of Defence's Red Teaming Handbook, is on the web and was not opened: this session has no web access, so what the page credits it for is inferred. The change does not touch that section.

This session had no shell, so it ran nothing. Each verified mark rests on reading the files named.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "A milestone's outside check", the bullet "Where it runs", "Start the red team in your own working copy, as that page says" | Not blocking. Review in a worktree does not say that. It says "Start every session in the main working copy", in its **In short** line, a section heading and its rules table. An author who works in a worktree of their own has a working copy that is not the main one, and the two pages then name different folders. That page's step 7 also says "the review writes no file in this repository", while here the record lands in the author's copy. The author's copy is the right place, since procedure endings commits a record about a branch in the copy that has the branch checked out. So this is an exception that is not labelled as one. Verified, read: all three pages. The defect register's open row of 2026-12-05 on this page already names the step 7 half, and row 29 of the review of 25bb36f names both; this change edits the bullet and leaves it. Say here that it is an exception to that page, and why. | deferred to the defect register's open row of 2026-12-05 on this page, which names review in a worktree's missing line for the outside check; M4 slice L7's scope is frozen to the rows its last review named for a fix. |
| 2 | step | The bullets "Where it runs" and "What you check before and after" | Not blocking. Both give an action for the same moment, "After its reply": remove the worktree, and run the comparison. Neither says which comes first. If the comparison finds another change, the author is told to "stop" and "undo nothing", and the page does not say whether the worktree is then removed or left for the person. The comparison itself gives the same result in either order, since `.gitignore` lists `.claude/worktrees/`. Verified, read: both bullets; `.gitignore`; step 6 of `docs/review-in-a-worktree.md`. Say to compare first, and to remove the worktree only when nothing else differs, or name the other default. | fixed: the comparison comes first; the worktree is removed when nothing else differs, and left for the person when something does. |
| 3 | enforcement | The bullet "What you check before and after", its last sentence | Not blocking. The sentence names two things the comparison does not see: a change to an ignored file, and one to the text of a file already untracked. It reads as the full list, and it is not. `git status --short` and `git diff COMMIT` read the author's files, not the repository's other state. They do not show a push, a commit on another branch or in the review worktree, a stash entry, or a file written outside the working copy. The template forbids a push, a merge and a commit, and only its words hold that. An author who gets a clean comparison could take it as proof that the red team kept to all of its limits. Inferred, from what the two commands report; nothing was run. Add that the comparison does not see a push, a commit elsewhere or a write outside the working copy. | fixed: the bullet says the comparison covers the working copy's files alone, and names a write elsewhere, a push and a commit on another branch among what it misses. |

## Checked with no finding

- trigger: the purpose sentence, the **In short** line and "When it runs" are unchanged and still name the milestone form. INDEX.md's alias row for it is already queued for slice Z, as row 12 of the review's findings says. Verified, read.
- placement: the new bullet is for the author and says nothing on how to attack, so "Thin by design" holds. The `ledger --add` sentence repeats a command procedure endings gives, but it is here for its order, only after the comparison is clean, which that page does not state. Verified, read.
- eval-case: the page is marked `proof: unproven` with `prove-by: M9`. Verified, read: its front matter.
- Also checked, under step: the counts are right. The first template has four placeholders, and the outside check's has five, `<folder>` among them, as the template file's five `input` lines do. The printed template matches the file's text. The comparison's two commands need no input but COMMIT, which the bullet defines. A commit of the record on the author's branch would show in `git diff COMMIT`, so the comparison would stop on it. Verified, read; the last is inferred.
- Also checked, under enforcement: the new rules row is tagged `prose`, which is true, since no check compares the two states. `python3 ws.py dispatch` does refuse the template. Verified, read: `wslib/dispatch.py` and `test_a_template_that_needs_a_shell_is_refused_before_anything_starts`.
