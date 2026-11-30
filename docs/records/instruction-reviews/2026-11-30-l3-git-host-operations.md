---
kind: record
last-reviewed: 2026-11-30
covers: docs/playbooks/git-host-operations.md
reviewed-at: 840689b, with the uncommitted change of the L3 builder
---

# Instruction review: docs/playbooks/git-host-operations.md

This records the instruction review of M4 slice L3's change to git-host operations, for its author and whoever works down it.

**In short:** 4 findings, 1 blocking: 4 contradiction.

## Scope

In scope: the uncommitted diff against 840689b to this page: the review gate's row of "What exists today and what is planned", the paragraph on this repository under "Which writes need a yes", the "Create a pull request" and "Publish and merge" rows of "The operations", and the draft row of "Rules". The rest of the page was read whole for lines the change makes stale.

Code read in the worktree: `ready`, `merge` and `review_gate` in `wslib/merge.py`; `gate`, `status`, `walk`, `refusals` and `pull_request_facts` in `wslib/mark.py`; `parts/review_gate.py` and its cases; the `direct_push` entry of `workspace.json`. Plan: `docs/plans/m4-fail-closed-guards-review-loop-and-evals.md`, sections "L3" and "G2 to G4 after Q128", criteria 37 to 40. Pages read beside it: `AGENTS.md` (Rules), `INDEX.md`, `docs/changing-the-machinery.md` (steps 5 and 6, and its Rules), `docs/playbooks/review-orchestrator.md` ("The mark" and step 2), and the uncommitted `README.md` diff.

Run: `python3 ws.py check` exited 0, so the page's links, `review-orchestrator.md#the-mark` among them, resolve. Verified.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "The operations", the "Publish and merge" row; "Which writes need a yes", the paragraph on this repository | Blocking. The row now reads "`python3 ws.py ready NUMBER`, then `python3 ws.py merge NUMBER` once CI passes on all three systems". That ties CI to the merge alone, so an agent publishes before CI passes. The contract says "Publish and merge it only after CI passes on Linux, macOS and Windows". This page's own Rules row and `changing-the-machinery.md` step 6, "Publish and merge once CI is green", say the same. The old row put "once CI passes" before both. Nothing else stops the early publish: `ws.py ready` reads no CI result, and its success line says "Merge it with python3 ws.py merge N once CI passes". The paragraph under "Which writes need a yes" can be read either way. Put "once CI passes on all three systems" before both commands. Verified: the row, `AGENTS.md` Rules, `ready` in `wslib/merge.py`. | fixed: the row and the paragraph say an agent publishes and merges only once every required check has passed; `ws.py ready`'s message no longer suggests publishing before CI |
| 2 | contradiction | "The operations", the "Create a pull request" row | Not blocking. The cell still says "its record names the tip you are about to open; if it does not, stop and run the review orchestrator first". The cell's new sentence, and the mark's order it links, make the tip a commit after the reviewed one. The records are committed after the review, then the mark. So the findings record never names the tip, and an agent following the cell runs the orchestrator again on a tip `review status` already reads as `reviewed`. That run is a delta round over records alone, whose own records commit moves the tip again (see the review-orchestrator record, finding 4). Make the test "`python3 ws.py review status` reads `reviewed` at the pushed tip". Verified: the cell; `walk` and `status` in `wslib/mark.py`. Inferred: the repeated round. | fixed: the cell accepts the tip whose `review status` reads `reviewed`, the reviewed commit plus record-only commits |
| 3 | contradiction | "Which writes need a yes", the paragraph on this repository; "The operations", the "Publish and merge" row | Not blocking. Both name one pull request an agent never publishes or merges: one that changes `.github/workflows/`. The uncommitted README's limits name a second. A pull request that changes the engine the checks load "is therefore merged by a person who has read it, or from a working copy on main", since `ws.py merge`'s calling code is the working copy's own. Name that case too, or link the README's limit. Verified: the README diff; `review_gate` in `wslib/merge.py` imports `wslib/mark.py` from the working copy. | fixed: both name a pull request that changes the engine the checks load, or one on a base with no review gate, as a person's to merge |
| 4 | contradiction | "What exists today and what is planned", the review gate's row | Not blocking. It says `review_gate` refuses a draft whose branch changes a machinery path or code "while its tip has no review mark". The hook refuses whenever the pushed tip does not read `reviewed`. That includes a tip with a mark on an ancestor and a later code commit (`delta`), a forged mark (`none`), and a branch not pushed. An agent with an earlier mark reads the row as a pass and meets a refusal. Say "while its pushed tip does not read `reviewed`", as `parts.md` and the orchestrator say. Verified: `_pull_request` in `parts/review_gate.py`; case "gh pr create --draft on machinery whose tip reads delta is refused". | fixed: the row says the gate refuses a tip that does not read `reviewed` |

## Checked with no finding

- trigger: the purpose line, the In short line and the routing table are unchanged, and still route creating, updating, retargeting and reading CI here and reviews to the orchestrator. Verified, read.
- enforcement: the Rules row's new tags each name a case that exists and shows its rule: `review_gate#gh pr create without --draft is refused`, `#gh pr ready is refused in favor of ws.py ready` and `#gh pr merge 5 is refused in favor of ws.py merge`. The publish-after-CI half stays `prose`, which is true. Verified, read.
- placement: the gate's detail is linked to `review-orchestrator.md#the-mark`, and the commands to `changing-the-machinery.md`, rather than restated in full. Verified, read.
- eval-case: the page is `proof: unproven` with `prove-by: M8`. Verified.
- The contradiction with `fix-a-bug.md`'s "Gates that need the review machinery wait for M4", which the "Create a pull request" row's "on the fix a bug path too" shares, is recorded once, in the review-orchestrator record, finding 6. Verified, read.
- The pinned-repository sentences match `_pull_request_fact`, which judges a mark only for this repository's `origin`, and `review_gate`, which refuses `gh pr ready` and `gh pr merge` in every repository. Verified, read.
