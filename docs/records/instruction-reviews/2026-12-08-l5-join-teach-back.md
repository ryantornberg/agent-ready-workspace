---
kind: record
last-reviewed: 2026-12-08
covers: docs/playbooks/teach-back.md
reviewed-at: f4390e2
---

# Instruction review: docs/playbooks/teach-back.md

This records the instruction review of the teach-back playbook as M4 slice L5 joins main at db61276, for the slice's author.

**In short:** 3 findings, 2 blocking: 2 contradiction, 1 step.

## Scope

In scope: the whole page, which main does not hold yet. It was read most closely against what main gained since the page's last review: the merge policy of slice L6, and the rule of procedure endings on a record about a branch.

Read beside it: `AGENTS.md`, `INDEX.md`, procedure endings, git-host operations, changing the machinery, the review orchestrator, the hand-off plan template, decisions 0023 and 0024, slices L5 and L6 of M4's plan, the open rows of `docs/records/defects.md` dated 2026-12-08, and the page's records `2026-12-07-l5-teach-back.md` and `2026-12-07-l5b-teach-back.md`. Code read: `wslib/teachback.py`, `wslib/mark.py` (`main_ref`, `fingerprint`, `walk`, `teach_back`, `gate`, `_teach_back`), `wslib/merge.py` (`ready`, `review_gate`), the `teach-back` arguments in the diff of `wslib/runner.py`, both `teach-back-*.txt` templates, `TeachBackGateTests` in `tests/test_merge_policy.py`, and the names of the cases the rules table cites.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | Step 7, and the end of the first paragraph of "The mark" | Blocking. Step 7 says that after a pass a pull request "can be published once the repository's other gates pass", and does not say by whom. "The mark" says `python3 ws.py ready` publishes where the policy is `person` when the head reads `passed`, then that "after a skip, or with no teach-back, the person publishes it on GitHub". Read together, a pass lets the agent publish. The contract says that in a team's workspace a person publishes and merges. Decision 0023 says this holds until M4's slice Z, and that the teach-back check is "a second gate, not a permission". Changing the machinery, git-host operations, the review orchestrator and the README each say so; this page, the one an agent is on when the mark is written, does not. Nothing stops the agent: the hook passes `ws.py ready` in a `person` repository, and the command then publishes. Say in both places that until slice Z the person publishes, with `python3 ws.py ready NUMBER` after a pass, or on GitHub without one. Marked blocking in doubt, since "When it runs" does say a person publishes there. Verified, read: the pages named, `ready` in `wslib/merge.py`, and the name of the `review_gate` case "ws.py ready passes where the policy is person: ws.py ready asks for the teach-back itself". Inferred: that an agent would read it so. | fixed: step 7 and "The mark" both say the person publishes, with which command, and that the check is a second gate, not a permission |
| 2 | contradiction | Step 6, the push | Blocking. The step is the agent's, and tells it, on a pull request's own branch, to "push that branch". By "When it runs", a pull request gets a teach-back only where a person publishes, which by the contract is a team's workspace. There a person pushes: git-host operations has the rule "In a team's workspace, a person pushes; the agent gives the command", and changing the machinery's step 5 says the same. So the push the step asks for falls in the repositories where an agent does not push. The exception the step states is only to what is pushed off main, not to who pushes. Procedure endings does not settle it: its row for such a record has "the session that wrote" it push, and here a person's command wrote it. Its section on a record about a branch also names only the review's mark and the fix record as pushed to the branch, and says any other waits for the next push. Say that in a team's workspace the agent gives the person the push command, and that the mark must be on the pull request's head before it is published. Marked blocking in doubt. Verified, read: step 6, "When it runs", the three pages named. | fixed: step 6 says the branch is pushed, and that in a team's workspace the agent gives the person the command |
| 3 | step | "The mark", and the table of commands, for a pull request based on a branch other than main | Not blocking. `ws.py teach-back` always takes the change from the merge base with main, and has no option for another base. The gate takes it from the pull request's own base. For a pull request stacked on another branch, the two changes differ, so a mark the command has just reported as `Recorded as passed` reads `none` at publish: "the change at the head is not the one that was explained". The same happens to a mark earned while stacked, once the branch below merges. The page says the mark counts at its own commit, and names neither case, so a person explains the change, and answers for the lower branch's changes too, for a mark that cannot publish. Say that the mark publishes only a pull request based on main, and that a stacked one waits until the branch below has merged. The README's limits say the like of a stacked branch's review mark. Settle it with the open row of the defect register on the base branch `ws.py ready` trusts, since one of its proposed fixes refuses any other base. Verified, read: `run` and `status` in `wslib/teachback.py`, `main_ref`, `teach_back` and `gate` in `wslib/mark.py`. Inferred: the refusal for a stacked pull request; not run. | fixed with c7e236b, which refuses any other base where a person publishes: "When it runs" says a stacked pull request waits |

## Checked with no finding

- trigger: the purpose line, the **In short** line and "When it runs" say who runs the command, when, and which two pages answer a nearby question. They agree with the catalog's row, with step 5 of the hand-off plan template, and with decision 0023's bullet that in an `agent` repository teach-back runs at a plan's approval only. Verified, read.
- enforcement: each part and case the rules table names exists, and each case's name fits its rule. The rows tagged `prose` say what the command or the tests hold. The command cannot check that a skipped change passes the size gate, and the row does not say it does. Verified, read. Inferred: the cases pass; not run.
- placement: the commit and the report are linked to procedure endings, not restated, and the reasons are left to decision 0024. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M6`. Verified, read.
- Also checked: both printed templates match the bodies of their files, line by line, and both files name this page. The sentence that only a `passed` head is published matches `_teach_back`, and a skip does not publish. Verified, read.
