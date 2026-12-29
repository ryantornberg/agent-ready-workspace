---
kind: record
last-reviewed: 2026-12-08
covers: docs/playbooks/review-orchestrator.md
reviewed-at: 12480c4, with the uncommitted change of the M4 slice L5 author
---

# Instruction review: docs/playbooks/review-orchestrator.md

This records the instruction review of the paragraph on the gate, which now names the refusal of another base, for the slice's author.

**In short:** no findings.

## Scope

In scope: the uncommitted diff against 12480c4 to this page, in `.dispatch/change.diff`. It changes the last sentence of "The gate", under "The mark": in a `person` repository, `ws.py ready` also refuses a pull request not based on the default branch. The rest of "The mark", the paragraphs after the steps and the rules table were read for lines that disagree with it.

Read beside it: `AGENTS.md`, `INDEX.md`, decision 0023, changing the machinery, git-host operations, procedure endings, the teach-back playbook, and the open rows of `docs/records/defects.md` dated 2026-12-08. Code read: `wslib/merge.py` (`review_gate`, `other_base`, `ready`), `wslib/mark.py` (`gate`, `_teach_back`), and `PersonOtherBaseTests` in `tests/test_merge_policy.py`.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the sentence matches `ready` and `other_base`, and still gives publishing and merging to a person until slice Z, as the contract does. Changing the machinery, git-host operations and decision 0023 say the same. Verified, read.
- step: the sentence describes a refusal and asks for no new step. The fetch before a stacked pull request is published is on the two pages that give the publish step. Verified, read.
- trigger: the purpose line, the **In short** line and "When it runs, and which page wins" are unchanged. Verified, read.
- enforcement: `test_ready_refuses_another_base_before_that_branch_s_engine_runs` holds the refusal. The rules row on publishing speaks of this repository only, so it needs no change. Verified, read. Inferred: the test passes; not run.
- placement: the paragraph already lists what each command refuses, and links decision 0023 for the policy. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M6`. Verified, read.
- Not counted again: who merges a change to the engine, and what an instance's CI runs, are open rows of the defect register on this paragraph, given to the pull request after L5. That the mark's order does not say who pushes in a team's workspace is older than this change. It is counted once, in `2026-12-08-l5-round-2-procedure-endings.md`, whose change now relies on it. Verified, read.
