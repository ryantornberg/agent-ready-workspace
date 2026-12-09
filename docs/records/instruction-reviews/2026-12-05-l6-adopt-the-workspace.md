---
kind: record
last-reviewed: 2026-12-05
covers: docs/adopt-the-workspace.md
reviewed-at: 04c6800, with the uncommitted change of the M4 slice L6 author
---

# Instruction review: docs/adopt-the-workspace.md

This records the instruction review of M4 slice L6's change to adopt the workspace, for its author and whoever settles its findings.

**In short:** 1 finding, 1 blocking: 1 contradiction (blocking).

## Scope

In scope: the uncommitted diff against 04c6800 to this page, which rewrites the "Who publishes a pull request" row of "What does not transfer" to name the merge policy. The whole page was read for lines the row must agree with: step 6, the done table and the rules table.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/decisions/0023-the-merge-policy.md`, `docs/changing-the-machinery.md`. Code read at 04c6800: `kit/kit.json` (the seeded `workspace.json` entry), `wslib/policy.py`, `wslib/mark.py` (`teach_back`, `_teach_back`), `workspace.json`, `outward-repos.json`. The reviewer had no shell and ran no test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "What does not transfer": the row "Who publishes a pull request" | Blocking. The row now says that in an instance "an agent opens drafts and publishes one only with a passed teach-back mark at its head, and a person merges". Three other statements say a person publishes, with no exception labelled: the page's own rules table, "In an instance, a person publishes pull requests."; step 6, "with a person publishing the pull request"; and the contract, "in a team's workspace, a person publishes and merges". The row replaced "In your instance, a person publishes, as the contract's rules say", and the contract did not change. Before slice L5 no teach-back mark can pass, so no agent publishes yet (verified, read: `mark.teach_back` answers `none`); after it, an agent in an instance following this row publishes against the contract and this page's rule. The row's last sentence has the same gap: naming the repository `agent` lets agents publish and merge, which the instance's contract line still forbids unless that line is changed too (inferred: the kit's handling of the contract was not read). Verified, read: this page's rules table and step 6, `AGENTS.md`. | fixed: the row now says a person publishes and merges, as the contract's rules say, and that an instance naming its repository `agent` changes its contract's rule to match |

## Checked with no finding

- step: the row's facts hold: the kit seeds `"merge_policy": {}` in the instance's `review_gate` entry, so every repository there reads as `person`, and an `agent` entry counts only when the outward-write list names the repository, so the row is right to name both files. Both are machinery, and step 6 already sends a change to them through a pull request. Verified, read: `kit/kit.json`, `wslib/policy.py` `read`.
- trigger: the page's purpose line and **In short** are unchanged and still describe it. Verified, read.
- enforcement: the row states no new must or never; the policy it describes is held by `review_gate` and the two commands, as decision 0023 says. Verified, read.
- placement: who publishes in an instance belongs in the table of what does not transfer, and the row links decision 0023 instead of restating it in full. Verified, read.
- eval-case: the page is marked `proof: unproven`, `prove-by: M5`. Verified, read.
