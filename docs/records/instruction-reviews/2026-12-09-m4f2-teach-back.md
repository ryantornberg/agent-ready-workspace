---
kind: record
last-reviewed: 2026-12-09
covers: docs/playbooks/teach-back.md
reviewed-at: fdd4873, with the uncommitted change of the author of the follow-up to M4 slice L5
---

# Instruction review: docs/playbooks/teach-back.md

This records the second instruction review of teach-back in the follow-up to M4 slice L5, for its author and whoever settles its findings.

**In short:** 1 finding, not blocking: 1 step.

## Scope

In scope: the diff against fdd4873 to this page, in `.dispatch/change.diff`. It adds one row to the rules table: "An agent never rebases or cherry-picks a commit a teach-back mark names; it stops, pushes nothing and reports, as step 6 says." The row is tagged `prose`. Steps 1 and 6, which it rests on, and the rest of the rules table were read for agreement.

Read beside it: `AGENTS.md`, `INDEX.md`, and `docs/procedure-endings.md` (the push table's row for pages in a worktree, and "When main has moved"). The reviewer read files with its read and search tools only, and ran no command, test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "Steps", step 6, against the new rule | Not blocking. Step 6 ends: "If one matches, stop: push nothing, and report it. The person then chooses: merge `origin/main` and push, which keeps the marked commit, or rebase, push, and run the teach-back again at the new commit." It does not say who carries out the choice. The agent stopped and reported, so it is the one the person answers. The new rule says the agent never rebases a marked commit, so it cannot carry out the second choice. Procedure endings' "When main has moved" settles it: "an agent never moves a commit a teach-back mark names here; the person may". The page itself still leaves the agent with a person's answer it may not act on. In step 6, say that the person rebases and pushes from their own terminal, and the agent may carry out only the merge. Verified, read: step 6, the rule row and procedure endings' paragraph. | fixed: step 6 now says the agent may carry out the merge, and the person rebases and pushes from their own terminal |

## Checked with no finding

- contradiction: the rule agrees with step 1, which says to bring a marked plan's branch up to date with a merge of main, not a rebase. It also agrees with step 6's stop, and with procedure endings' "an agent never moves a commit a teach-back mark names". The push table's row for pages in a worktree waits for step 6's check before `git pull --rebase`. Verified, read.
- trigger: the purpose line, the **In short** line and "When it runs" are unchanged. Verified, read in the diff.
- enforcement: the new "never" is tagged `prose`, which states truly that no hook or check holds it. Step 6's comparison of `git log --format=%H origin/main..HEAD` with the marks' file names is the agent's own check. Verified, read.
- placement: the rule is a table row that points to step 6 for how. It does not restate procedure endings' push table. Verified, read.
- eval-case: the page is marked `proof: unproven`, `prove-by: M6`. Verified, read.

## Re-check

A fresh session's reading after the fix round. It read the page as the author left it, steps 1 and 6 and the rules table in particular, and the diff against fdd4873 in `.dispatch/change.diff`. It read files with its read and search tools only, and ran no command, test or check.

| # | Verdict | Evidence |
|---|---|---|
| 1 | Confirmed fixed. | Step 6 now reads: "merge `origin/main` and push, which keeps the marked commit, and which the agent may carry out; or rebase, push, and run the teach-back again at the new commit, which the person does from their own terminal." The agent is left only the choice it may act on, and the rule row "An agent never rebases or cherry-picks a commit a teach-back mark names" agrees with it. Verified, read. |

**What a fix broke:** nothing found. The person's choice to rebase now also says where they do it. That agrees with step 1, "after a rebase, the person runs the teach-back again", and with step 3, which already runs the command in the person's own terminal. Step 6's push still follows procedure endings for who pushes. Not blocking. Verified, read.

**What the first reading missed:** nothing found. Not blocking. Verified, read.
