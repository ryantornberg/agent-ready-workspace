---
kind: record
last-reviewed: 2026-12-07
covers: docs/playbooks/review-orchestrator.md
reviewed-at: 49ee42d
---

# Instruction review: docs/playbooks/review-orchestrator.md

This records the instruction review of the review orchestrator as M4 slice L6 leaves it after merging main, for its author.

**In short:** 1 finding, not blocking: 1 contradiction.

## Scope

In scope: the diff against fe788c7 to this page, in `.dispatch/change.diff`: one sentence on the merge policy, added at the end of **The gate.** under "The mark". The whole page was read for other statements on publishing and merging: the **In short** line, the table of what exists today, and the rules table.

Read beside it: `AGENTS.md`, `INDEX.md`, decision 0023 as the diff adds it, `docs/changing-the-machinery.md`, the defect register's rows the diff adds, and the slice's earlier record of this page. Code read: `wslib/merge.py` (`merge_policy`, `review_gate`, `merge`, `ready`), `wslib/mark.py` (`teach_back`, `gate`, `_teach_back`), `wslib/policy.py`, `parts/review_gate.py` (`_merges`, `_pull_request`) and the case names in `parts/review_gate.cases.json`. The reviewer had no shell and ran no command, test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "The mark": **The gate.** | Not blocking. The paragraph names one older base on which both commands refuse, "a base from before slice L3". Since this change there is a second: on a base from before slice L6, the manifest has no `merge_policy`, so `ws.py merge` reads `person` and refuses an agent, and the base's engine does not know `--ready`, so `ws.py ready` says a person publishes. Changing the machinery's step 6 and decision 0023 both name that case; this paragraph does not. An agent in this repository, whose policy is `agent`, would expect a reviewed head on such a base to publish. Both refusals name the person, so nothing goes wrong beyond a lost step. Add the L6 base beside the L3 one, or link changing the machinery's step 6 for both. The defect register already holds an open row for this. Verified, read: `review_gate` and `merge_policy` in `wslib/merge.py`, `docs/changing-the-machinery.md`, the register's row. | queued for the defect register, which holds it with the same gap in git-host operations: the row on the pull requests a person publishes and merges |

## Checked with no finding

- step: the added sentence asks no new step, and the commands and the decision it names exist. Verified, read.
- trigger: the purpose sentence, the **In short** line, "When it runs, and which page wins" and the headings are unchanged by the diff. Verified, read.
- enforcement: the refusals the sentence states are real. `gate` refuses a publish in a `person` repository with no passed teach-back mark, the hook's cases refuse an agent's `ws.py merge` with no entry and with a `person` entry, and `ws.py merge` refuses itself away from a person's terminal. The sentence gives a person the publish and the merge there, as the contract does. Verified, read.
- placement: one sentence, linked to decision 0023, in the paragraph on the gate it adds to. Verified, read.
- eval-case: the page is marked `proof: unproven` with `prove-by: M6`. Verified, read: its front matter.
