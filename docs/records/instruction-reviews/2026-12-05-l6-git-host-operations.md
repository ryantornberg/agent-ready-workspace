---
kind: record
last-reviewed: 2026-12-05
covers: docs/playbooks/git-host-operations.md
reviewed-at: 04c6800, with the uncommitted change of the M4 slice L6 author
---

# Instruction review: docs/playbooks/git-host-operations.md

This records the instruction review of M4 slice L6's change to git-host operations, for its author and whoever settles its findings.

**In short:** 1 finding, 1 blocking: 1 contradiction (blocking).

## Scope

In scope: the uncommitted diff against 04c6800 to this page. It adds the merge policy to the paragraph on publishing and merging under "Which writes need a yes", to the "Publish and merge" row of "The operations", and to the rules table's row on draft pull requests, with a new case tag. The rest of the page was read for lines that must agree: the "What exists today" table, the "Create a pull request" row, and the rules on who pushes.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/decisions/0023-the-merge-policy.md`, `docs/changing-the-machinery.md`, `docs/procedure-endings.md`. Code read at 04c6800: `wslib/merge.py` (`review_gate`, `ready`), `wslib/mark.py` (`teach_back`, `_teach_back`), `parts/review_gate.py` (`_merges`), `parts/review_gate.cases.json`. The reviewer had no shell and ran no test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "Which writes need a yes", the paragraph on publishing and merging; "The operations", the "Publish and merge" row; the rules table, the row on draft pull requests | Blocking. All three now say that where the merge policy is `person`, "the default for a team's workspace, an agent publishes only with a passed teach-back mark at the head, and a person merges". The rule row replaced "in a team's workspace, a person publishes and merges", which matched the contract; the contract still says exactly that, with no exception, and the paragraph cites "the contract's rules table" for the rest. Before slice L5 no mark can pass, so `ws.py ready` refuses every pull request in a `person` repository today (verified, read: `mark.teach_back`); after it, an agent following this page in a team's workspace publishes where the contract says a person does. The fix is a labelled exception here or a change to the contract's line, which M4's plan queues under criterion 49 (inferred from the plan's criteria list). Verified, read: `AGENTS.md`, the three places on this page. | fixed: the page now says a person publishes and merges in a `person` repository until M4's slice Z names the merge policy in the contract (criterion 49), and that `ws.py ready`'s teach-back check is a gate there, not a permission, in all three places |

## Checked with no finding

- step: the operations row and the paragraph name commands that exist, `python3 ws.py ready NUMBER` and `python3 ws.py merge NUMBER`, and send the agent to changing the machinery for them; the refusals an agent meets in a `person` repository name the person, so step 5's "if one is refused, go to step 7" covers them. Verified, read: `wslib/merge.py`, `wslib/mark.py`.
- trigger: the page's purpose line, **In short** and routing table are unchanged. Verified, read.
- enforcement: the rule row's new tag, `review_gate#ws.py merge where the repository has no merge_policy entry is refused`, names a case that exists and shows the refusal; the teach-back half is covered by the row's `prose` tag. Verified, read: `parts/review_gate.cases.json`.
- placement: the page already held who publishes and merges in this paragraph and row, and links decision 0023 and changing the machinery instead of restating the policy's details. Verified, read.
- eval-case: the page is marked `proof: unproven`, `prove-by: M8`. Verified, read.
