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
