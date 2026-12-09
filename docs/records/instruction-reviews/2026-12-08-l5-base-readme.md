---
kind: record
last-reviewed: 2026-12-08
covers: README.md
reviewed-at: c7e236b, with the uncommitted change of the M4 slice L5 author
---

# Instruction review: README.md

This records the instruction review of the README's line on which base `ws.py ready` publishes into, for the slice's author.

**In short:** no findings.

## Scope

In scope: the uncommitted diff against c7e236b to this page, in `.dispatch/change.diff`. It changes one clause in "What is checked, and by what", in the row on who publishes and merges: in a `person` repository, `ws.py ready` also refuses a pull request not based on the default branch. The limits on the merge policy, the review gate, stacked branches and the base's engine were read for lines the clause makes false.

Read beside it: `AGENTS.md`, `INDEX.md`, decision 0023, changing the machinery, git-host operations, the teach-back playbook, and the open rows of `docs/records/defects.md`. Code read: `wslib/merge.py` (`ready`, `other_base`, `merge_policy`, `review_gate`), `wslib/mark.py` (`gate`, `_teach_back`), and `OtherBase` and its two subclasses in `tests/test_merge_policy.py`.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the clause agrees with `other_base`, which refuses a base other than the default branch when the policy at the default branch's commit is `person`. It agrees with decision 0023, changing the machinery and the teach-back playbook as changed. The limit on the merge policy's hook speaks of `ws.py merge`, which still reads the base commit's policy. The limit on the base's engine already says that the code that calls the gate is the working copy's own, which covers `other_base` too. Verified, read.
- step: the row asks no step of an agent, and the commands and the decision it names exist. Verified, read.
- trigger: the page's opening and headings are unchanged, and the row still limits the refusal to a repository whose policy is `person`. Verified, read.
- enforcement: the row names `ws.py ready` as what enforces it, at publish. `test_ready_refuses_another_base_before_that_branch_s_engine_runs` holds the refusal, and `test_ready_still_publishes_a_stacked_pull_request` holds that an `agent` repository is not refused. Verified, read. Inferred: the tests pass; not run.
- placement: the row gives the rule in one clause and leaves the reason to decision 0023, which it links. Verified, read.
- eval-case: the change asks no new behavior of an agent. The command holds the refusal. Verified, read.
