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

## Re-check

A fresh session at the driver tier re-checked the page on 2026-11-30, at f34e739, where the fix round is committed: the page as `git diff 434f429 f34e739 -- docs/playbooks/git-host-operations.md` changes it, and the code fixes of 1e9765a. Code read at f34e739: `ready` and `review_gate` in `wslib/merge.py`, `status` in `wslib/mark.py`. Run: `merge.review_gate('.', '434f429', 'f34e739')`; the full before-shell chain on `gh pr ready 5` and `gh pr merge 5`; `python3 ws.py check`, exit 0.

| # | Verdict | Evidence |
|---|---|---|
| 1 | Settled. | The "Publish and merge" row puts "once every required check has passed on all three systems" before both commands. The paragraph under "Which writes need a yes" says an agent "once CI passes on Linux, macOS and Windows publishes it ... and merges it". `ready`'s message now says "ws.py ready does not read CI: run it only once every required check has passed". Verified, read. |
| 2 | Settled. | The cell also accepts a tip whose `python3 ws.py review status` reads `reviewed`. `status` reads a tip past the marked commit over record-only commits as `reviewed`, through `walk`. Verified, read. |
| 3 | Settled. | Both places name a pull request that changes the engine the checks load as a person's to merge. The "Publish and merge" row also names one on a base with no review gate. The paragraph under "Which writes need a yes" does not, though the disposition says both do. Nothing is lost, since `ws.py ready` and `ws.py merge` print that case themselves: `merge.review_gate` on base 434f429 says a person publishes and merges. Verified, run and read. |
| 4 | Settled. | The row says the gate refuses a tip that "does not read `reviewed`". Verified, read. |

What a fix broke: nothing found.

What the first reading missed: nothing found.

## Re-check 2

A fresh session at the worker tier re-checked the page on 2026-11-30, at 108e228, after fix round 2. The round left the page unchanged (`git diff f34e739 108e228 -- docs/playbooks/git-host-operations.md` is empty), so this re-check asks whether its code, 94677c1, made the page false. The first re-check raised no finding on this page. Code read at 108e228: `review_gate` in `wslib/merge.py`; `_pull_request` in `parts/review_gate.py`. Run: `merge.review_gate('.', '434f429', '108e228')`; the full before-shell chain on `gh pr create --draft --base main --head m4/l3 --title x --body y`, `gh pr ready 5` and `gh pr merge 5`; `python3 ws.py check`, exit 0.

| # | Verdict | Evidence |
|---|---|---|
| — | No finding to re-check. | The "Publish and merge" row's "one on a base whose engine has no review gate" is a person's to merge still holds: `merge.review_gate('.', '434f429', '108e228')` says so. The review gate's row in "What exists today and what is planned" still holds: the chain refuses the draft on this branch, whose pushed tip reads `none`. Verified, run. |

What a fix broke: nothing found.

What the first reading missed: nothing found.

Author's disposition of re-check 2, in fix round 3: nothing left to settle: every item of re-check 2 on this page reads settled.

## Re-check 3

A fresh session at the driver tier re-checked the page on 2026-11-30, at b3acd7d, after fix round 3. The round left the page unchanged (`git diff 108e228 b3acd7d -- docs/playbooks/git-host-operations.md` is empty), so this re-check asks whether its code, 81b5e8a, made the page false. Re-check 2 left nothing to settle. 81b5e8a changes neither `wslib/merge.py` nor `_pull_request` in `parts/review_gate.py`. Run: `merge.review_gate('.', '434f429', 'b3acd7d')`; the full before-shell chain on `gh pr create --draft --base main --head m4/l3 --title x --body y`, `gh pr create --base main --head m4/l3 --title x --body y`, `gh pr ready 5` and `gh pr merge 5`; `python3 ws.py check`, exit 0.

| # | Verdict | Evidence |
|---|---|---|
| — | No item to re-check. | The review gate's row in "What exists today and what is planned" still holds: the chain refuses the draft on this branch because its pushed tip b3acd7d9b5cf reads `none`, and refuses the same command without `--draft`. The "Publish and merge" row still holds: `merge.review_gate('.', '434f429', 'b3acd7d')` says a person merges a pull request whose base engine has no review gate. The chain refuses `gh pr ready 5` (by `review_gate`) and `gh pr merge 5` (by `outward_write`, which runs first in the chain). Verified, run. |

What a fix broke: nothing found.

What the first reading missed: nothing found.

Author's disposition of re-check 3, at the settle: nothing left to settle: every item of re-check 3 on this page reads settled.
