---
kind: record
last-reviewed: 2026-12-29
covers: docs/changing-the-machinery.md
reviewed-at: 21d4f8c, with the uncommitted change of the second H1 join's author
---

# Instruction review: docs/changing-the-machinery.md

This records the instruction review of changing the machinery as the second H1 join brings in main's newer text, for its author.

**In short:** no findings. Two linked pages disagree with step 6 in this folder; the author confirms that main's versions, which the join is to bring, agree.

## Scope

In scope: the page's change since the base commit `21d4f8c`. That is steps 5 and 6 of "The path for a machinery change", and the `ws.py ready` row and the new row on an engine change under "Rules". The rest of the page was read for statements the change makes false.

Read beside it: `AGENTS.md`, `INDEX.md`, the change in `.dispatch/change.diff`, the README as changed, `docs/playbooks/git-host-operations.md`, `docs/playbooks/review-orchestrator.md`, decision 0023, the L5 and L6 sections and the change entries of the M4 plan, `docs/records/defects.md` in part, `kit/seed/ci.yml`, `kit/kit.json` by search, `workspace.json` in part, `wslib/merge.py`, `wslib/mark.py` in part and `parts/review_gate.cases.json` by search. The other pages the contract and the index link to were not opened.

The folder holds the branch's commit, not the join. Main's newer files are not in it: `docs/playbooks/teach-back.md`, the teach-back mark's reader, and the check of a stacked pull request's base in `ws.py ready`. Claims that rest on them are marked inferred. The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: step 6 and the new Rules row agree with each other, with the README's bullet on the engine that runs the gate, and with the maintainer's answer of 2026-12-08, Q155, in the plan. The worktree step 6 names, detached at `origin/main` while another session holds the main copy, fits the contract's rule on worktrees. Verified. Two linked pages disagree in this folder; see "To confirm once the join is whole" below.
- step: `python3 ws.py ready NUMBER` and `python3 ws.py merge NUMBER` exist, and the working copy an engine change is merged from is defined, with the fetch before it. Verified: `ready` and `merge` in `wslib/merge.py`. That `ready` reads the default branch's policy for a stacked pull request, and so needs the fetch, is inferred.
- trigger: the purpose line and the **In short** line are unchanged and still fit. Verified.
- enforcement: the new row is tagged `prose` and says neither command refuses an engine change, which is true of the code here: `gate` in `wslib/mark.py` refuses a range that changes `.github/workflows/` and names no engine path. The two cases the `ws.py ready` row names exist. Verified. That `tests/test_merge_policy.py` holds the base-branch refusal is inferred, since that test is not in this folder's copy.
- placement: no new finding; see "Already on record" below.
- eval-case: the page is unproven, with `prove-by: M4`. Verified.

Also checked:

- **An instance's CI.** Step 5 says it runs on three systems, on each pull request and each push to main, not on a push of another branch, and has no review gate step. Verified: `kit/seed/ci.yml`. The sentence leaves out the weekly schedule, which matters to no step here.
- **The contract.** "Until M4's slice Z names the merge policy in the contract, the contract's rule holds there" agrees with `AGENTS.md`. Verified.
- **Already on record, not counted again.** Step 6 still says the policy is "read from the base commit", though `review_gate` reads the working copy's manifest, and it holds history that belongs in decision 0023; this change makes the step longer. The register holds both as "`README.md`, `docs/changing-the-machinery.md` and decision 0004: the merge policy's wording", open. That row's third point, no Rules row for an engine change, is fixed by this change. Verified.
- **To confirm once the join is whole.** In this folder, `docs/playbooks/git-host-operations.md` says a change to the engine "is a person's to publish and merge", and its "Publish and merge" row says a person merges one. "The gate" in `docs/playbooks/review-orchestrator.md` says such a pull request "is merged by a person who has read it". Step 6 now lets an agent merge it from main. Left that way, the conflict would be a blocking one: an agent would skip a person that a linked procedure requires. Not counted, because the register gives that fix to the follow-up pull request after L5, whose text this change carries. Inferred that the join brings both pages in line. No check compares them, so read both before the commit.
- **The teach-back link.** `docs/playbooks/teach-back.md` is not in this folder. Inferred that the join brings it; the `links` check fails the commit if it does not.
