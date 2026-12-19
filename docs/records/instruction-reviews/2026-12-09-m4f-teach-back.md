---
kind: record
last-reviewed: 2026-12-09
covers: docs/playbooks/teach-back.md
reviewed-at: 7436f6e, with the uncommitted change of the author of the follow-up to M4 slice L5
---

# Instruction review: docs/playbooks/teach-back.md

This records the instruction review of teach-back as the follow-up to M4 slice L5 changes it, for its author and whoever settles its findings.

**In short:** 1 finding, not blocking: 1 step.

## Scope

In scope: the diff against 0724164 to this page, in `.dispatch/change.diff`, under "Steps". Step 1 now pushes a plan's commit to main before the person is asked, or asks the person who pushes to do it. Step 6 says that when main has moved, only the records' commit is rebased. The rest of "Steps", "When it runs" and "The mark" were read for agreement.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/procedure-endings.md` ("The push", "Off main", "When main has moved", "A record about a branch"), decision 0024's place in the index, and the defect register's row on a plan's teach-back mark after a rebase. The reviewer had no shell and ran no command, test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "Steps", step 1 | Not blocking. Step 1 says "For a plan, push its commit to main first, as procedure endings says, and only then ask the person". Procedure endings' push table pushes nothing for pages when you are off main, such as a plan revised on its slice's branch. Plans are record paths, and a teach-back's records go with the branch. Step 1 covers a workspace where a person pushes, but not this case. It gives no default: wait until the branch merges, explain the plan from main, or ask without the push and report it. An agent that follows "as procedure endings says" pushes nothing and cannot reach "only then". Inferred, from the two pages; no such run was made. | fixed: step 1 now says a plan on another branch needs no push, since that branch reaches main with a merge commit, which keeps each commit's id |

## Checked with no finding

- contradiction: the reason step 1 gives, that a rebase or a cherry-pick gives the commit a new id and main would hold a mark of a commit it does not have, matches the defect register's row and procedure endings' new paragraph. Step 6's "only their commit is rebased" follows from step 1's push. Verified, read.
- trigger: the purpose line, the **In short** line and "When it runs" are unchanged. Verified, read.
- enforcement: the new push is a step with no "must" or "never" beyond it. Procedure endings' new stop backs it, and finding 1 of that page's record covers how that stop can be carried out. Verified, read.
- placement: step 1 links procedure endings for how to push, and does not restate its table. Verified, read.
- eval-case: the page is marked `proof: unproven`, `prove-by: M6`. Verified, read.

## Re-check

A fresh session at the worker tier re-checked the page on 2026-12-09. It worked in a folder at d142b39 that holds the pages as the author left them, with the change, `git diff 0724164` with the pages, in `.dispatch/change.diff`. Read: "Steps" and "The mark" on the page; procedure endings' "The push" and "When main has moved"; the review orchestrator's "The mark"; `wslib/teachback.py` and `wslib/mark.py` for the mark's file name. The session had no shell, so nothing was run.

| # | Verdict | Evidence |
|---|---|---|
| 1 | Settled. | Step 1 now limits the push to "a plan committed on main", and says "A plan on another branch, such as a slice's, needs no push here: that branch reaches main with a merge commit, which keeps every commit's id." That gives the off-main case a default, and matches changing the machinery's rule that a pull request merges with a merge commit, never a squash or a rebase. Verified, read. |

What a fix broke:

- Not blocking, step. Step 6's new check, moved here from procedure endings, compares commits "with the names of the marks under `docs/records/reviews/marks/`". That folder also holds review marks, `<tip>.json` beside `<tip>-teach-back.json`, as `wslib/mark.py`'s `mark_path` and `wslib/teachback.py`'s `SUFFIX` show. Both are named for the commit's first 12 characters, so the check matches as step 6 says, but a review mark also stops the push, though only a teach-back mark is at risk here. Say "the teach-back marks, the files ending `-teach-back.json`". Verified, read: both modules. Inferred: that a review mark would sit on one of main's unpushed commits, which is rare.

What the first reading missed:

- Not blocking, step. Step 1's new reason for a plan on another branch, that a merge commit "keeps every commit's id", holds only while the branch is not rebased before it merges. The review orchestrator's "Collecting" and the README's limits treat a branch rebased onto a new main as a normal case. A plan's commit marked on such a branch gets a new id, and step 6's check reads only main's unpushed commits, so nothing stops it. Say that a branch whose plan holds a teach-back mark is brought up to date by a merge of main, not a rebase, or that a rebase runs the teach-back again. Verified, read: step 1, step 6 and "Collecting". Inferred: that such a rebase happens.

Author's dispositions after the re-check, 2026-12-09: fixed, step 6 compares with the teach-back marks alone, the files ending `-teach-back.json`; fixed, step 1 says to bring a branch whose plan holds a mark up to date with a merge of main, and that after a rebase the person runs the teach-back again. No further re-check.
