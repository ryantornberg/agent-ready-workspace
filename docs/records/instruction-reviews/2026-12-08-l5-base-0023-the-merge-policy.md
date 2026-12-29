---
kind: record
last-reviewed: 2026-12-08
covers: docs/decisions/0023-the-merge-policy.md
reviewed-at: c7e236b, with the uncommitted change of the M4 slice L5 author
---

# Instruction review: docs/decisions/0023-the-merge-policy.md

This records the instruction review of decision 0023's amendment on which branch's policy `ws.py ready` reads, for the slice's author.

**In short:** 1 finding, not blocking: 1 contradiction.

## Scope

In scope: the uncommitted diff against c7e236b to this page, in `.dispatch/change.diff`. It adds an amendment to "Which manifest counts" under "Decision", a bullet on stacked pull requests under "What it gave up", and a last bullet under "Options rejected". The rest of the record was read for agreement with them.

Read beside it: `AGENTS.md`, `INDEX.md`, the decision record template, decision 0024, the teach-back playbook, changing the machinery, git-host operations, the README's limits, the entry on Q156 in M4's plan, the open rows of `docs/records/defects.md`, and the page's record `2026-12-08-l5-join-0023-the-merge-policy.md`. Code read: `wslib/merge.py`, `wslib/mark.py` (`gate`, `_teach_back`), and `tests/test_merge_policy.py` from `Policy` on.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "Options rejected", the new last bullet, against "What it gave up": "Some spellings get past the hook" | Not blocking. "Some spellings get past the hook" starts "Beside the runners the last rejected option names". Until this change the last rejected option was "Refusing an agent's `ws.py merge` by the hook alone", which names `uv run`. The change adds "Refusing another base in every repository" after it, and that option names no runner. So the pointer now leads to the wrong bullet, and a reader cannot tell which runners get past the hook. Put the new option before the one on the hook alone, which leaves the accepted text as it is. Verified, read: both sections and the diff. | fixed: the new option sits before the one on the hook alone, which is the last again |

## Checked with no finding

- contradiction, the rest: the amendment matches the code. `other_base` asks GitHub for the default branch, and for any other base reads the policy at that branch's commit there and refuses a `person` one before the base's engine runs. `ws.py merge` still reads the base commit's policy. "A merge changes that branch alone" is read as the content of the branch merged into; the helper also retargets stacked pull requests and deletes the merged branch, as changing the machinery says. The count of `gh` calls is right: one more always, two in all for another base. Verified, read.
- step: the record asks no step of an agent. For a stacked pull request in a `person` repository it gives both ways on: a person publishes it on GitHub, or it waits for the default branch. Verified, read.
- trigger: the title and the **In short** line are unchanged and still true. That `INDEX.md` has no row for this record is an open row of the defect register, left to slice Z, so it is not counted again. Verified, read.
- enforcement: `test_ready_refuses_another_base_before_that_branch_s_engine_runs` holds the new refusal, `test_the_gate_alone_would_take_the_policy_from_the_other_branch` shows the gap it closes, and `test_ready_still_publishes_a_stacked_pull_request` holds the rejected option's reason. Each new text carries its date and who amended it, in a form the template allows. Verified, read. Inferred: the tests and the `decisions` check pass; not run.
- placement: the route the rule closes and its cost belong in this record, and the pages that give the steps link it. Verified, read.
- eval-case: the change asks no new behavior of an agent that the command does not hold. Verified, read.
- Also seen, outside the page: the defect register's first row, which describes this gap, is still `open`, though c7e236b holds the fix. The register is a record, not a guidance page, so this is not a finding here. Verified, read.
