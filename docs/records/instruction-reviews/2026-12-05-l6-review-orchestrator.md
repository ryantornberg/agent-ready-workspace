---
kind: record
last-reviewed: 2026-12-05
covers: docs/playbooks/review-orchestrator.md
reviewed-at: 04c6800, with the uncommitted change of the M4 slice L6 author
---

# Instruction review: docs/playbooks/review-orchestrator.md

This records the instruction review of M4 slice L6's change to the review orchestrator, for its author and whoever settles its findings.

**In short:** 1 finding, 1 blocking: 1 contradiction (blocking).

## Scope

In scope: the uncommitted diff against 04c6800 to this page, one sentence added to **The gate.** under "The mark". The rest of the page was searched for other statements on publishing and merging: the table of what exists today and the rules table's row on draft pull requests.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/decisions/0023-the-merge-policy.md`, `docs/changing-the-machinery.md`. Code read at 04c6800: `wslib/merge.py` (`review_gate`), `wslib/mark.py` (`gate`, `_teach_back`, `teach_back`), `parts/review_gate.py` (`_merges`). The reviewer had no shell and ran no test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "The mark": **The gate.** | Blocking. The added sentence says that where the merge policy is `person`, "`ws.py ready` also needs a passed teach-back mark at the head", in a paragraph where `ws.py ready` is how an agent publishes. So once a teach-back mark can pass, an agent publishes in a `person` repository, the default for a team's instance. The contract says "in a team's workspace, a person publishes and merges", with no exception, and the sentence labels none. Before slice L5 no mark can pass (verified, read: `mark.teach_back`), so no agent publishes there yet. The fix is a labelled exception or the contract's line, which M4's plan queues under criterion 49 (inferred from the plan's criteria list). Verified, read: `AGENTS.md`, this paragraph. | fixed: the page now says a person publishes and merges in a `person` repository until M4's slice Z names the merge policy in the contract (criterion 49), and that `ws.py ready`'s teach-back check is a gate there, not a permission |

## Checked with no finding

- step: the sentence names commands that exist and asks no new step; an agent's `ws.py merge` in a `person` repository is refused by the hook and by the command, as it says. Verified, read: `parts/review_gate.py` `_merges`, `wslib/merge.py` `review_gate`.
- trigger: the page's purpose line, **In short** and section headings are unchanged. Verified, read.
- enforcement: the sentence states no new must or never; the refusals it names are held by `review_gate`'s cases and the commands, as decision 0023 says. The rules table's row on draft pull requests is scoped to this repository, whose entry is `agent`, so it needs no new tag. Verified, read.
- placement: one sentence on the policy, linked to decision 0023, sits in the paragraph on the gate it adds to. Verified, read.
- eval-case: the page is marked `proof: unproven`, `prove-by: M6`. Verified, read.
