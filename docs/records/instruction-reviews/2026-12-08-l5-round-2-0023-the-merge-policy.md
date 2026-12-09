---
kind: record
last-reviewed: 2026-12-08
covers: docs/decisions/0023-the-merge-policy.md
reviewed-at: 12480c4, with the uncommitted change of the M4 slice L5 author
---

# Instruction review: docs/decisions/0023-the-merge-policy.md

This records the instruction review of decision 0023's amendment on how many git calls `ws.py ready` makes, for the slice's author.

**In short:** no findings.

## Scope

In scope: the uncommitted diff against 12480c4 to this page, in `.dispatch/change.diff`. It adds an amendment to the last bullet of "What it gave up", on the git calls the policy costs. The rest of the record was read for agreement with it, mainly "Which manifest counts" and the bullet on stacked pull requests.

Read beside it: `AGENTS.md`, `INDEX.md`, the decision record template, decision 0024, the page's record `2026-12-08-l5-base-0023-the-merge-policy.md`, and the open rows of `docs/records/defects.md` dated 2026-12-08. Code read: `wslib/merge.py` (`origin`, `_json_at`, `merge_policy`, `review_gate`, `other_base`, `ready`), `wslib/mark.py` (`_rev`, `teach_back`, `gate`, `_teach_back`) and `wslib/teachback.py` (`status`, `verify`).

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the amendment matches the code. For the default branch, `other_base` returns before any git call, and the gate in the base's engine reads the list and the origin, the two calls the bullet counts. For another base, `other_base` looks up the default branch's commit with `_rev`, and `merge_policy` reads its manifest, its list and the origin. In a `person` repository, `_teach_back` then reads the mark and its records. "That count" follows the sentence on `ws.py ready`, and the amendment names that command, so the count for `ws.py merge` is left as it was. Verified, read.
- step: the record asks no step of an agent. Verified, read.
- trigger: the title and the **In short** line do not sum up the calls, so neither needs an edit. Verified, read.
- enforcement: the amendment carries its date and who made it, inside the list item it extends, as the template allows. It claims no check. Verified, read. Inferred: the `decisions` check passes; not run.
- placement: the cost of the policy belongs under "What it gave up". Verified, read.
- eval-case: the amendment asks no behavior of an agent. Verified, read.
- Not counted again: that the `agent` bullet names no exception for a change to the engine or to `.github/workflows/` is an open row of the defect register, given to the pull request after L5. Verified, read.
