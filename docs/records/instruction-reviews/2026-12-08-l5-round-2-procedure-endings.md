---
kind: record
last-reviewed: 2026-12-08
covers: docs/procedure-endings.md
reviewed-at: 12480c4, with the uncommitted change of the M4 slice L5 author
---

# Instruction review: docs/procedure-endings.md

This records the instruction review of procedure endings' lines on a teach-back's records and who pushes them, for the slice's author.

**In short:** 1 finding, 1 blocking: 1 step (blocking).

## Scope

In scope: the uncommitted diff against 12480c4 to this page, in `.dispatch/change.diff`. Under "A record about a branch" it adds a teach-back's mark and dispatch records to the records the section covers, and to those pushed to the branch. In the push table's row for pages off main, it changes who pushes such a record from the session that wrote it to whoever its procedure names. The **In short** line, "Where the commit goes", "Off main" and the rules table were read for lines that disagree with them.

Read beside it: `AGENTS.md`, `INDEX.md`, the teach-back playbook, the review orchestrator's steps and "The mark", the fix record template, handoff's lines on a kept note, git-host operations, changing the machinery, and the page's records `2026-12-05-l7-procedure-endings.md` and `2026-12-07-l6-merge-procedure-endings.md`. Code read: `wslib/teachback.py` and `wslib/mark.py` (`walk`, `teach_back`, `gate`).

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what an agent would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "The push": the row "Pages, off main", column "Who pushes" | Blocking. The cell now says a record the exception covers "is pushed by whoever its procedure names". The section it points to names three such procedures, and only teach-back says who pushes: the agent in this repository, a person in a team's workspace. The review's mark says "commit the records" and "commit the mark", each "and push", and speaks only of the author. The fix record template says to "commit and push the record once more". Neither says who pushes in a team's workspace, and the cell gives no default. An agent there that settles its own review, or finishes a fix, is told to push and finds nobody else named, so it pushes the branch. Git-host operations has the rule "In a team's workspace, a person pushes; the agent gives the command", and this table's own row for machinery says the same. The old text had the session push, which was wrong there too; the new text is better for teach-back and leaves the other two open. Add the default to the cell: where the procedure names nobody, the agent in this repository, and in a team's workspace a person, whom the agent gives the command. Marked blocking in doubt, since changing the machinery's step 5 does give the push to a person for a machinery branch. Verified, read: the cell, the three procedures, git-host operations and changing the machinery. Inferred: that an agent would push. | fixed: the cell names who pushes in this repository and in a team's workspace, for every record the exception covers |

## Checked with no finding

- contradiction: the section now lists a teach-back's records, and says a pull request's are pushed to its branch at once, as step 6 of the playbook does. The reason given is true: the gate reads the mark from the head's own tree. A plan's teach-back on main, or in a worktree made for pages, stays a change of pages only, as the section's opening says. On another branch with no pull request, it waits for the branch's next push, as "any other such record" does. The **In short** line, "Off main" and the rules row on records already allow for a record whose procedure pushes it. Verified, read.
- trigger: the purpose line, the **In short** line and the headings are unchanged, and the index's row for this page still fits. Verified, read.
- enforcement: the two rules rows on a record about a branch are tagged `prose`, which is still true, and the change adds no must or never of its own. Verified, read.
- placement: this page owns where a record is committed and pushed. It names the teach-back's case in one sentence and links the playbook's steps. Verified, read.
- eval-case: the page is a reference page with no proof mark. The new behavior is asked of an agent by the teach-back playbook, marked unproven with `prove-by: M6`. Verified, read.
