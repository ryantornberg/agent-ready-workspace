---
kind: record
last-reviewed: 2026-12-08
covers: docs/changing-the-machinery.md
reviewed-at: f4390e2
---

# Instruction review: docs/changing-the-machinery.md

This records the instruction review of changing the machinery as M4 slice L5 joins main at db61276, for the slice's author.

**In short:** no findings.

## Scope

In scope: the diff against db61276 to this page, in `.dispatch/change.diff`. It changes one clause in step 6 of "The path for a machinery change": "which slice L5 brings" is gone, and teach-back is linked. The rest of the step, the paragraph on `python3 ws.py merge NUMBER` and the rules table were read for lines that disagree with it.

Read beside it: `AGENTS.md`, `INDEX.md`, decision 0023, the teach-back playbook, git-host operations, procedure endings, the README's limits, the entries of 2026-12-08 in M4's plan, the open rows of `docs/records/defects.md` of that date, and the page's record `2026-12-08-l6-join-changing-the-machinery.md`. Code read: `wslib/merge.py` and `wslib/mark.py` (`teach_back`, `gate`, `_teach_back`, `run_from_base`).

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the step still says that a person publishes and merges in a `person` repository until slice Z changes the contract, so the mark gives an agent no leave to publish. The rules row says the same. Who merges a change to the engine, and what an instance's CI runs, still differ between pages. Both are open rows of the defect register that the maintainer gave to the pull request after L5, so they are not counted again. Verified, read.
- step: the link to teach-back resolves. The step lists what happens on a base from before slice L3 and from before L6, and not on a base from between L6 and L5. There `ws.py ready` in a `person` repository refuses a passed mark too, since the base's engine reads none. No finding: this repository is `agent`, so no mark is asked for here, and that engine's refusal tells an instance's person to publish. Verified, read: `run_from_base`, and the lines of `teach_back` the diff removes.
- trigger: the purpose line, the **In short** line and the headings are unchanged. The link gives a reader whose publish is refused a way to the playbook. Verified, read.
- enforcement: the rules row tags the teach-back refusal `prose`, beside the two hook cases it can name, and `tests/test_merge_policy.py` holds the refusal. Verified, read. Inferred: the tests pass; not run.
- placement: the step names the mark and leaves how it is earned to the playbook. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M4`. Verified, read.
