---
kind: record
last-reviewed: 2026-12-08
covers: docs/playbooks/teach-back.md
reviewed-at: 12480c4, with the uncommitted change of the M4 slice L5 author
---

# Instruction review: docs/playbooks/teach-back.md

This records the instruction review of the teach-back playbook's lines on the push, a plan explained again and publishing, for the slice's author.

**In short:** 2 findings, none blocking: 2 step.

## Scope

In scope: the uncommitted diff against 12480c4 to this page, in `.dispatch/change.diff`. It rewrites the push in step 6 and the paragraph on errors after the steps, adds two sentences to "The mark" on a branch that holds several plans, and adds a rule that an agent does not publish after a pass where a person publishes. The whole page was read for lines that disagree with them.

Read beside it: `AGENTS.md`, `INDEX.md`, procedure endings as the same change leaves it, the hand-off plan template, size the work, git-host operations, changing the machinery, the README's limits, the decision record template, decisions 0023 and 0024, and the page's records `2026-12-08-l5-join-teach-back.md` and `2026-12-08-l5-base-teach-back.md`. Code read: `wslib/teachback.py`, `wslib/mark.py` (`main_ref`, `merge_base`, `left_out`, `fingerprint`, `walk`, `teach_back`, `gate`), `wslib/merge.py` (`other_base`, `ready`), `tests/test_teach_back.py`, and the names of the cases the rules table cites.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | Step 6, the push in a team's workspace | Not blocking. The step covers a plan's records and a pull request's, but gives one command for a team's workspace, `git push origin HEAD`. It fits a pull request's branch, and a plan on main in the main working copy. It does not fit the other two places a plan can be. In a worktree made for pages, procedure endings pushes with `git push origin HEAD:main`; the command here makes a branch on the remote instead, and the plan and its mark do not reach main. On a branch off main with no pull request, procedure endings pushes nothing, and the report names the commits. The old text tied the command to the pull request's branch more closely, since it followed that exception in one run of sentences; now "In this repository the agent pushes" stands between them and reads as a rule for both kinds. Limit the command to a pull request's branch, and say that a plan's records are pushed by the person as procedure endings' table says. Not blocking, since a person runs the command and nothing reaches main that should not. Verified, read: step 6, the old text in the diff, and "The push" and "Off main" in procedure endings. Inferred: what the push does from a worktree's branch; not run. | fixed: the command is for a pull request's branch, and a plan's records follow the table in procedure endings |
| 2 | step | "When it runs", the paragraph that starts "The command takes the change from main", and step 2 | Not blocking. The same change adds to decision 0024 that the default branch must be called `main`, and that in a `person` repository with no `main` a person publishes on GitHub. This page does not say so. It is the page an agent follows, and the decision record template puts a rule on the page that owns it and the reason in the record. In an instance whose default branch has another name, the agent asks the person to run a command that always stops with "HEAD has no merge base with main", and the page's list of causes does not hold that one. The paragraph also tells a pull request to wait until it is "based on main", which never comes there. Add one sentence: the command needs a branch called `main`; without one, do not ask for a teach-back, and report that the person publishes on GitHub. Not blocking, since the command stops before it asks for any words, writes nothing and names main in its error, and step 2 lets a person publish without a teach-back. Verified, read: `main_ref`, `merge_base`, `run`, decision 0024 and the template. Inferred: that an instance will have such a branch; `no_force_push` allows for one, with its `branch` setting. | fixed: "When it runs" says the command stops in a repository with no `main`, and what to do then |

## Checked with no finding

- contradiction: the paragraph on errors matches `run`: a pass at the commit stops every run there, and once its mark is committed `--plan` may name another plan or the same one. With no plan, a change that passed is refused. The sentence that a pass on one plan stands for the whole head matches the fingerprint, which leaves out `docs/plans/`. "Have the person explain each plan" agrees with "When it runs", and step 2 still labels the case where a person approves without one. Step 6 and procedure endings now both say a pull request's records are pushed at once. Verified, read.
- trigger: the purpose line, the **In short** line and the two cases of "When it runs" are unchanged, and agree with the catalog's row. That `INDEX.md` has no row for this page was left to slice Z by an earlier record, so it is not counted again. Verified, read.
- enforcement: the new rule is tagged `prose`, which is true: the `review_gate` hook passes `ws.py ready` where the policy is `person`, and the command then publishes a head with a pass. The rule starts "Where a person publishes", so it agrees with the contract and with step 7, and stays true after slice Z. Every other tag is unchanged, and the cases named exist. Verified, read. Inferred: the cases pass; not run.
- placement: the commit, the push and the report link procedure endings. Who pushes is stated here because procedure endings now leaves that to the procedure, so it is not a restated rule. Why a plan's pass stands for the whole head stays in decision 0024. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M6`. Verified, read.
