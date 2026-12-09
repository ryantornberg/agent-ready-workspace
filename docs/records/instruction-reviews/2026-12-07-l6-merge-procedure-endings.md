---
kind: record
last-reviewed: 2026-12-07
covers: docs/procedure-endings.md
reviewed-at: 49ee42d
---

# Instruction review: docs/procedure-endings.md

This records the instruction review of procedure endings as M4 slice L6 leaves it after merging main, for its author.

**In short:** 1 finding, not blocking: 1 contradiction.

## Scope

In scope: the diff against fe788c7 to this page, in `.dispatch/change.diff`: the "Who pushes" cell of the push table's row "Machinery, on its own branch". The whole page was read for agreement with it, "A record about a branch" and "Off main" included.

Read beside it: `AGENTS.md`, `INDEX.md`, decision 0023 as the diff adds it, `docs/changing-the-machinery.md` (steps 5 and 6), `docs/adopt-the-workspace.md`, `docs/playbooks/review-orchestrator.md`'s "The mark", and the slice's earlier record of this page. Code read: `wslib/policy.py`, `parts/review_gate.py` (`_merges`) and `kit/kit.json`. The reviewer had no shell and ran no command, test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "The push": the row "Machinery, on its own branch", column "Who pushes" | Not blocking. The cell says "in a team's workspace, a person pushes the branch, publishes and merges", with no exception, and then that the merge policy there is `person` "by default". It does not say what holds when a team sets `agent`. Adopt the workspace and decision 0023 allow that: the team names its repository `agent`, changes its contract's rule, and agents publish and merge. This page is synced, so in such an instance the cell still gives both to a person, against the instance's own contract. It matches the contract as the kit ships it, and an agent that follows it hands the work to a person, so nothing is written that should not be. Say "unless its merge policy names it `agent`" for publishing and merging. Verified, read: the cell, `docs/adopt-the-workspace.md`, decision 0023, `kit/kit.json`, which classes `docs/` as synced and `AGENTS.md` as seeded. | fixed, in the merge of main at `ea5fdb1`: the cell gives publishing and merging to a person unless the merge policy names the repository `agent` |

## Checked with no finding

- step: the cell says who pushes the branch, who publishes and who merges, here and in a team's workspace, so the gap the earlier record found is closed. Its two links resolve. Verified, read.
- trigger: the purpose sentence, the **In short** line and the headings are unchanged by the diff. Verified, read.
- enforcement: the cell says the `person` policy refuses an agent's `ws.py merge`. `_merges` refuses it unless the policy reads `agent`, and the rules table needs no new row for it. Verified, read.
- placement: the cell links changing the machinery for the path and decision 0023 for the policy, and adds one clause of its own. Verified, read.
- eval-case: the cell asks no new behavior of an agent. The page is a reference page, which carries no proof mark. Verified, read: its front matter.
