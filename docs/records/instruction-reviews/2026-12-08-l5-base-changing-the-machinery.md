---
kind: record
last-reviewed: 2026-12-08
covers: docs/changing-the-machinery.md
reviewed-at: c7e236b, with the uncommitted change of the M4 slice L5 author
---

# Instruction review: docs/changing-the-machinery.md

This records the instruction review of the page's lines on which base `ws.py ready` publishes into, for the slice's author.

**In short:** 1 finding, not blocking: 1 step.

## Scope

In scope: the uncommitted diff against c7e236b to this page, in `.dispatch/change.diff`. It changes one sentence in step 6 of "The path for a machinery change", and the row of "Rules" on publishing with `python3 ws.py ready NUMBER`. The rest of step 6, the paragraph on `python3 ws.py merge NUMBER` and the rules table were read for lines that disagree with them.

Read beside it: `AGENTS.md`, `INDEX.md`, decision 0023, the teach-back playbook, git-host operations, procedure endings, "The gate" on the review orchestrator's page, the README's limits, the entries of 2026-12-08 in M4's plan, the open rows of `docs/records/defects.md`, and the page's record `2026-12-08-l5-join-changing-the-machinery.md`. Code read: `wslib/merge.py`, `wslib/mark.py` (`gate`, `_teach_back`, `run_from_base`), `tests/test_merge_policy.py` from `Policy` on, and the names of the `review_gate` cases the row cites.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "The path for a machinery change", step 6, the changed sentence | Not blocking. The sentence starts with "There", a `person` repository, and ends "for any other base it reads the default branch's policy too". The command makes that read in every repository, since a base's own manifest may say `agent`. So it reaches this repository, where agents publish stacked pull requests: `other_base` needs the commit GitHub has at main to be in the clone, and refuses until it is. An agent publishing a stacked pull request has no reason to fetch main, whose newest commit is neither the pull request's base nor its head. The page says "fetch first" only in the paragraph on `ws.py merge`, and only for the base and head commits. Say in step 6 that for a base other than the default branch, `ws.py ready` reads the default branch's policy in every repository, so run `git fetch origin` first. Not blocking, since the refusal names that command and nothing is published. Verified, read: `other_base` and `ready` in `wslib/merge.py`, and `test_a_default_branch_commit_this_clone_does_not_hold_asks_for_a_fetch`. Inferred: how often a clone lacks that commit. | fixed: step 6 says the read is made in every repository, and asks for the fetch first |

## Checked with no finding

- contradiction: the step first says the policy is read from the base commit, and the changed sentence adds the default branch's "too", which is what the code does. Both still say a person publishes and merges in a `person` repository until slice Z, as the contract does. Git-host operations, the review orchestrator and the adoption page name the teach-back refusal and not the new one. That leaves them shorter, not false, and each leaves publishing there to a person. Who merges a change to the engine, and what an instance's CI runs, are open rows of the defect register given to the pull request after L5, so they are not counted again. Verified, read.
- trigger: the purpose line, the **In short** line and the headings are unchanged. Verified, read.
- enforcement: the row names `tests/test_merge_policy.py` for the new refusal, and `PersonOtherBaseTests` there holds it, the refusal before the other branch's engine runs included. The tag stays `prose` beside two hook cases that exist, which is right, since no part makes this refusal. Verified, read. Inferred: the tests pass; not run.
- placement: the step gives the rule and leaves the route it closes to decision 0023, which it links. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M4`. Verified, read.
