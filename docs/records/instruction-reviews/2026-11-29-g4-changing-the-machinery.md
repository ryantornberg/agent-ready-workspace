---
kind: record
last-reviewed: 2026-11-29
covers: docs/changing-the-machinery.md
reviewed-at: d6f2562, with the uncommitted change of the G4 builder
---

# Instruction review: docs/changing-the-machinery.md

This records the instruction review of M4 slice G4's one-line change to the machinery page, for its author and whoever works down it.

**In short:** 1 finding, not blocking: 1 enforcement.

## Scope

In scope: the uncommitted diff against d6f2562 to this page, one row of "Rules": the rule that an agent merges with `python3 ws.py merge NUMBER`, whose last sentence now says `outward_write` refuses every other merge by an agent, a plain `gh pr merge --merge` included, and whose tag adds that case. The rest of the page was read for statements the change makes stale: the **In short** line, steps 5 and 6, the paragraph on `ws.py merge`, the paragraph on the branch rule with its `direct_push` and `no_admin_merge` bullets, and the other rows of "Rules".

Code read at d6f2562: `parts/outward_write.py` (the allow list and its refusal message) and its case "gh pr merge --merge on the listed repository is refused: an agent merges with ws.py merge (M4 slice G4)". Plan: section "G4: Guard gaps outside the parser", its gh allow-list item, and "G2 to G4 after Q128". Pages read beside it: `AGENTS.md`, `INDEX.md`, the README's `outward_write` row and bullet, decision 0004's G4 amendment, and the README's record, `2026-11-29-g4-readme.md`, whose finding 2 this edit settles.

Run: the full before-shell chain, `python3 ws.py hook before-shell --tool claude-code`, in the G4 worktree on nine merge routes. `python3 ws.py check` with this record in place. Verified.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | enforcement | Rules, the row on `python3 ws.py merge NUMBER` | Not blocking. The row says "`outward_write` refuses every other merge by an agent". It refuses every merge made through gh: `gh pr merge 71 --merge`, with `--auto` or `--match-head-commit`, `gh api -X PUT .../pulls/71/merge`, `gh api -X POST .../merges` and a `gh api graphql` merge are refused. A merge made another way is not its to refuse: `git merge m4/l2` and a `curl` call to the merge endpoint pass it. The branch rule on GitHub, `direct_push` and the README's `outward_write` limits cover those, so no agent is led into harm, but the rule claims more of one hook than it does. Say "every other merge through `gh`". Verified: the full chain refuses the five gh lines with exit 2 and passes `git merge m4/l2`, the `curl` line and `python3 ws.py merge 71` with exit 0. | fixed: the row says `outward_write` refuses every other merge an agent makes through `gh`. |

## Checked with no finding

- contradiction: the new sentence agrees with the README's `outward_write` row and bullet and with decision 0004's G4 amendment, which each say `gh pr merge` is refused on a listed repository and an agent merges with `python3 ws.py merge`. The `no_admin_merge` bullet and rows stay true of that hook. The paragraph that says `ws.py merge` runs `gh pr merge NUMBER --merge --match-head-commit SHA` does not conflict: that call is the helper's own process, which no hook judges. Verified, read and run.
- step: `python3 ws.py merge 71`, the way the row names, passes the full chain. Verified, run.
- trigger: the **In short** line and the steps are unchanged, and the rule sits in "Rules" beside the other merge rules. Verified, read.
- placement: the merge rule belongs on this page, which steps 5 and 6 and the merge paragraphs already hold; the hook's own scope stays in the README and decision 0004, linked from here. Verified, read.
- eval-case: the page is `proof: unproven` with `prove-by: M4`, and the sentence names a hook's behavior with a case, not an agent's judgment. The row's new tag names a case that exists and refuses `gh pr merge 5 --merge`. Verified, read and run.
