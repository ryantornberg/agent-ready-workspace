---
kind: record
last-reviewed: 2026-12-08
covers: docs/adopt-the-workspace.md
reviewed-at: 12480c4, with the uncommitted change of the M4 slice L5 author
---

# Instruction review: docs/adopt-the-workspace.md

This records the instruction review of the adoption page's row on who publishes a pull request, for the slice's author.

**In short:** no findings.

## Scope

In scope: the uncommitted diff against 12480c4 to this page, in `.dispatch/change.diff`. It changes the row "Who publishes a pull request" of "What does not transfer": `ws.py ready` also refuses a pull request not based on the default branch, and the person then publishes on GitHub. Step 6, the done table and the rules table were read for lines that disagree with it.

Read beside it: `AGENTS.md`, `INDEX.md`, decisions 0023 and 0024, the teach-back playbook, changing the machinery and git-host operations. Code read: `wslib/merge.py` (`merge_policy`, `other_base`, `ready`), `wslib/mark.py` (`gate`, `_teach_back`), and `PersonOtherBaseTests` in `tests/test_merge_policy.py`.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: with an empty `merge_policy` the default branch reads `person`, so `other_base` refuses every other base, as the row says. Neither refusal asks who runs the command, so "whoever runs it" holds for both. The row still leaves publishing and merging to a person, as the contract, step 6 and the rules table do. Decision 0023 also lets such a pull request wait until it is based on the default branch. The row leaves that out, which makes it shorter, not false. Verified, read.
- step: the row gives a way on for each refusal: the teach-back playbook for the mark, and GitHub without one or on another base. Verified, read.
- trigger: the purpose line, the **In short** line and the row's first cell are unchanged. Verified, read.
- enforcement: `test_ready_refuses_another_base_before_that_branch_s_engine_runs` holds the new refusal. The rules row on who publishes in an instance stays `prose`, which is right. Verified, read. Inferred: the test passes; not run.
- placement: the row says what an adopter meets, and links the playbook for the mark and decision 0023 for the policy. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M5`. Verified, read.
