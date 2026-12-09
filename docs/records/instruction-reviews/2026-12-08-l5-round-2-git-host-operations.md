---
kind: record
last-reviewed: 2026-12-08
covers: docs/playbooks/git-host-operations.md
reviewed-at: 12480c4, with the uncommitted change of the M4 slice L5 author
---

# Instruction review: docs/playbooks/git-host-operations.md

This records the instruction review of the page's lines on which base `ws.py ready` publishes into, for the slice's author.

**In short:** no findings.

## Scope

In scope: the uncommitted diff against 12480c4 to this page, in `.dispatch/change.diff`. It changes the "Publish and merge" row of "The operations", which gains the refusal of another base and a fetch before a stacked pull request is published, and the rules row on draft pull requests. "Which writes need a yes", the "Retarget" row and the rest of the rules table were read for lines that disagree with them.

Read beside it: `AGENTS.md`, `INDEX.md`, changing the machinery, decision 0023, the teach-back playbook, procedure endings, and the open rows of `docs/records/defects.md` dated 2026-12-08. Code read: `wslib/merge.py` (`review_gate`, `other_base`, `ready`), and `PersonOtherBaseTests` and `AgentOtherBaseTests` in `tests/test_merge_policy.py`.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the row and the rule match `other_base`, and step 6 of changing the machinery, which the row links. "In every repository" means whatever the merge policy says, and the next sentence still leaves a pinned repository to a person. Under "Which writes need a yes", the sentence on what an agent may do after slice Z names the mark and not the base. That is shorter, not false. Verified, read.
- step: `other_base` needs the commit GitHub has at the default branch to be in the clone, so the fetch the row asks for is the right one, and it comes before the publish. A clone that also lacks the base or the head gets a refusal that names the same command. Verified, read.
- trigger: the purpose line, the **In short** line and the routing table are unchanged. Verified, read.
- enforcement: no part makes the new refusal, so the rule's `prose` tag covers it, beside hook cases that hold the rest of the row. `tests/test_merge_policy.py` holds the refusal, as changing the machinery says. Verified, read. Inferred: the tests pass; not run.
- placement: the row already held what `ws.py ready` refuses, and leaves the reason to decision 0023, which the page links. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M8`. Verified, read.
- Not counted again: who publishes and who merges a change to the engine, where this row and the paragraph under "Which writes need a yes" differ, is an open row of the defect register, given to the pull request after L5. Verified, read.
