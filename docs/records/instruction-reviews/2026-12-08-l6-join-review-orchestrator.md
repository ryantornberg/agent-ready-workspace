---
kind: record
last-reviewed: 2026-12-08
covers: docs/playbooks/review-orchestrator.md
reviewed-at: fc38ad7
---

# Instruction review: docs/playbooks/review-orchestrator.md

This records the instruction review of the review orchestrator as M4 slice L6 joins main at ea5fdb1, for the slice's author.

**In short:** 1 finding, not blocking: 1 contradiction.

## Scope

In scope: the diff against ea5fdb1 to this page, in `.dispatch/change.diff`: one sentence on the merge policy, added at the end of **The gate.** under "The mark". The whole page was read for other statements on publishing and merging, the text slice L4 brought to main included: the **In short** line, the table of what exists today, the paragraph after the steps, "The finding lifecycle" and "Rules".

Read beside it: `AGENTS.md`, `INDEX.md`, `README.md`, decision 0023, `docs/changing-the-machinery.md`, `docs/procedure-endings.md`, `docs/playbooks/git-host-operations.md`, the defect register's rows on slice L6, and the page's earlier records `2026-12-05-l6-review-orchestrator.md`, `2026-12-07-l6-merge-review-orchestrator.md`, `2026-12-07-l4-join-review-orchestrator.md` and `2026-12-08-l4r4-review-orchestrator.md`. Code read: `wslib/merge.py`, `wslib/mark.py`, `wslib/policy.py` in the diff, `wslib/review.py` (`not_a_person`), `parts/review_gate.py` and the case names in `parts/review_gate.cases.json`.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "The mark": **The gate.** | Not blocking. The paragraph names one older base on which both commands refuse, "a base from before slice L3". Since this slice there is a second. On a base from before slice L6, the manifest has no `merge_policy`, so `ws.py merge` reads `person` and refuses an agent, and the base's engine does not know `--ready`, so `ws.py ready` says a person publishes. Step 6 of changing the machinery and decision 0023 both name that case. An agent here, where the policy is `agent`, would expect a reviewed head on such a base to publish. Both refusals name the person, so the cost is a lost step. Add the L6 base beside the L3 one, or link step 6 for both. This is finding 1 of `2026-12-07-l6-merge-review-orchestrator.md`, which the author queued for the defect register; the register's row, which also names git-host operations, is still open, and the text is unchanged. Verified, read: the paragraph, `review_gate` and `merge_policy` in `wslib/merge.py`, step 6, decision 0023, the register's row. | queued for the defect register, as before: the row on the pull requests a person publishes and merges, which also holds git-host operations' half |

## Checked with no finding

- step: the added sentence asks no new step, and the commands and the decision it names exist. The mark's order, which ends at opening the draft, is the same under either policy. Verified, read.
- trigger: the purpose line, the **In short** line, "When it runs, and which page wins" and the headings are unchanged by the diff. Verified, read.
- enforcement: the refusals the sentence states are real. `gate` refuses a publish in a `person` repository with no passed teach-back mark, `review_gate`'s cases refuse an agent's `ws.py merge` with no entry and with a `person` entry, and `ws.py merge` checks for a person at a terminal itself. The tags on the rules row about draft pull requests name cases that exist. Verified, read. Inferred: the cases pass; not run.
- placement: one sentence, linked to decision 0023, in the paragraph on the gate it adds to. Slice L4's rules on settling findings are about writing a mark, and say nothing on who publishes or merges. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M6`. Verified, read.
