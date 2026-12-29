---
kind: record
last-reviewed: 2026-12-08
covers: docs/adopt-the-workspace.md
reviewed-at: f4390e2
---

# Instruction review: docs/adopt-the-workspace.md

This records the instruction review of adopt the workspace as M4 slice L5 joins main at db61276, for the slice's author.

**In short:** no findings.

## Scope

In scope: the diff against db61276 to this page, in `.dispatch/change.diff`. It changes one row of "What does not transfer", on who publishes a pull request: the teach-back mark now exists, its owner earns it as the playbook says, and without one the person publishes on GitHub. The rest of the page was read for lines that disagree with the row.

Read beside it: `AGENTS.md`, `INDEX.md`, decision 0023, the teach-back playbook, changing the machinery, git-host operations, procedure endings, `kit/kit.json` by search, and the open rows of `docs/records/defects.md` dated 2026-12-08. Code read: `wslib/merge.py` (`ready`, `review_gate`, `merge_policy`), `wslib/mark.py` (`gate`, `_teach_back`), `wslib/policy.py` and `wslib/teachback.py`.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the row still says first that a person publishes and merges, as the contract does, so the mark reads as a second gate and not as leave for an agent to publish. That matches decision 0023, step 6 of the page itself and its rules row. `ws.py ready` does not ask who runs it, as "whoever runs it" says. Verified, read. The one way round the mark, a pull request based on a branch that names the repository `agent`, is finding 2 of the record on decision 0023, which owns that rule.
- step: the link to the teach-back playbook resolves, and the playbook is synced to an instance with the rest of `docs/`. To let agents publish, the row names the setting, the list and the contract's rule to change, as decision 0023 does. Verified, read.
- trigger: the purpose line, the **In short** line and the row's first cell are unchanged. Verified, read.
- enforcement: `_teach_back` refuses a publish in a `person` repository unless the head reads `passed`, and `tests/test_merge_policy.py` holds that for a missing mark and for a skip. The hook's refusal of an agent's `ws.py merge` has its case. Verified, read. Inferred: the tests and cases pass; not run.
- placement: the row says what differs in an instance and links the two pages that hold the method and the reason. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M5`. Verified, read.
