---
kind: record
last-reviewed: 2026-12-09
covers: docs/procedure-endings.md
reviewed-at: 7436f6e, with the uncommitted change of the author of the follow-up to M4 slice L5
---

# Instruction review: docs/procedure-endings.md

This records the instruction review of procedure endings as the follow-up to M4 slice L5 changes it, for its author and whoever settles its findings.

**In short:** 3 findings, none blocking: 2 step, 1 eval-case.

## Scope

In scope: the diff against 0724164 to this page, in `.dispatch/change.diff`. The "Who pushes" cell of the push table's row "Machinery, on its own branch" adds "but for what that page leaves to a person". A new paragraph opens "When main has moved": a commit a teach-back mark names is pushed before the person explains it, and is never among the commits that section moves. If it is, stop, push nothing, and report. The whole of "The push" was read for agreement, "Off main" and "A record about a branch" included.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/teach-back.md` (steps 1 and 6, "The mark"), `docs/changing-the-machinery.md` (step 6), decision 0006 on which pages carry a proof mark, and the defect register's row on a plan's teach-back mark after a rebase. Searched: `evals/cases/` for teach-back. The reviewer had no shell and ran no command, test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "When main has moved", the new first paragraph | Not blocking. "If one is, stop" gives no way to tell whether a commit about to be moved is one a teach-back mark names. The mark's name holds the commit, `docs/records/reviews/marks/<branch>/<commit>-teach-back.json`, as teach-back's "The mark" says. The page could name the check, such as comparing `git log --format=%H origin/main..main` with those file names. After the stop, "the teach-back runs again once the plan's commit is pushed" names nobody to push the plan's commit, which still needs the rebase this section just refused. So the plan and its records stay unpushed with no next step. Verified, read: both pages. Inferred: that an agent cannot find the marked commit from this page alone. | fixed: teach-back's step 6 now gives the check, the marks' names against `git log --format=%H origin/main..HEAD`, and the person's two ways on, merge and push or rebase and run the teach-back again |
| 2 | step | "The push", the row "Pages only, in a worktree" | Not blocking. The new stop sits under "When main has moved", which the main copy's row links. The worktree row runs `git pull --rebase origin main` itself and does not link that section. So a plan committed in a worktree, with its teach-back records, is rebased when main has moved, and nothing stops it. That is the case the paragraph says never happens. Apply the stop to the worktree row too, or link the section from it. Verified, read: the table and the section. | fixed: the worktree row now runs the same check before its `git pull --rebase` |
| 3 | eval-case | "When main has moved", the new first paragraph | Not blocking. The paragraph asks new behavior of an agent: stop and push nothing when a commit a teach-back mark names would be moved. This is a reference page, which carries no `proof` or `prove-by` mark under decision 0006, and no eval case names teach-back. The behavior belongs to teach-back, which is marked `prove-by: M6`. The rule could live in teach-back's step 6, with a link from here. Or it stays here, with no case yet, as a known gap. Verified: a search of `evals/cases/` for "teach-back" and "teach_back" found nothing; the front matter read. | fixed: the rule moved to teach-back's step 6, a page marked `prove-by: M6`; this page links it and asks nothing of its own |

## Checked with no finding

- contradiction: the machinery row's new clause agrees with changing the machinery's step 6, which leaves a change to `.github/workflows/`, an engine change's publishing, and a base from before slice L3 or L6 to a person. The new paragraph agrees with teach-back's step 1. Verified, read.
- trigger: the purpose line, the **In short** line and the headings are unchanged. Verified, read.
- enforcement: the new stop says "never" of a commit this section moves. It carries no rules row and no check, and its result is a mark that names a commit main lacks, not a write where an agent may not. The rules table's `prose` rows cover the page's other rules. Verified, read.
- placement: the machinery row links changing the machinery and does not restate what it leaves to a person. Where the teach-back rule should live is covered by finding 3. Verified, read.

## Re-check

A fresh session at the worker tier re-checked the page on 2026-12-09. It worked in a folder at d142b39 that holds the pages as the author left them, with the change, `git diff 0724164` with the pages, in `.dispatch/change.diff`. Read: "The push", its table and "When main has moved"; teach-back's steps 1 and 6 and "The mark"; `wslib/teachback.py` and `wslib/mark.py` for the mark's file name; changing the machinery's step 6. The session had no shell, so nothing was run.

| # | Verdict | Evidence |
|---|---|---|
| 1 | Settled. | Teach-back's step 6 now gives the check: "compare the first 12 characters of each in `git log --format=%H origin/main..HEAD` with the names of the marks under `docs/records/reviews/marks/`". Mark files are named by `tip[:12]`, as `mark_path` in `wslib/mark.py` builds them, so the comparison finds a marked commit. After the stop it names the person's two ways on: "merge `origin/main` and push, which keeps the marked commit, or rebase, push, and run the teach-back again at the new commit." Verified, read. |
| 2 | Settled. | The row "Pages only, in a worktree" now runs `git pull --rebase origin main` only "once [teach-back's step 6] finds no marked commit among those it moves", and teach-back's step 6 names "its row for a worktree" among the pushes the check covers. Verified, read. |
| 3 | Settled. | The rule moved to teach-back's step 6, a page marked `prove-by: M6`. This page's "When main has moved" now opens with one sentence that says why a marked commit is not moved and links the check, and asks no steps of its own. Verified, read. |

What a fix broke:

- Not blocking, contradiction. The new opening sentence says "a commit a [teach-back] mark names must not be moved here", with no exception. Teach-back's step 6, which it links, lets the person choose to "rebase, push, and run the teach-back again at the new commit", which moves the marked commit. The "here" means the agent's push under this section, and the link leads to the exception, so an agent that follows the link is not misled. Label the person's choice as the exception, such as "an agent never moves one here; the person may, as teach-back's step 6 says". Verified, read: both pages.

What the first reading missed:

- Nothing new in the scope. The machinery row's clause "but for what that page leaves to a person" agrees with changing the machinery's step 6 as it now stands, which leaves the publishing of an engine change to a person and lets an agent merge one only from a working copy on main. Verified, read.

Author's dispositions after the re-check, 2026-12-09: fixed, the opening sentence now says an agent never moves a marked commit here, and the person may, as teach-back's step 6 says. No further re-check.
