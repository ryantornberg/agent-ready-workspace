---
kind: record
last-reviewed: 2026-11-30
covers: docs/changing-the-machinery.md
reviewed-at: 840689b, with the uncommitted change of the L3 builder
---

# Instruction review: docs/changing-the-machinery.md

This records the instruction review of M4 slice L3's change to the machinery page, for its author and whoever works down it.

**In short:** 3 findings, 1 blocking: 1 step (blocking), 1 contradiction, 1 trigger. The blocking one: step 6 sends an agent to `ws.py ready` and `ws.py merge`, which fail with an argument error, and name no way on, for any pull request whose base engine has no `review gate` command, this slice's own pull request among them.

## Scope

In scope: the uncommitted diff against 840689b to this page. That is steps 5 and 6 of "The path for a machinery change", the paragraph on `python3 ws.py merge NUMBER`, the changed merge row and the new `ws.py ready` row of the rules table, and the review date. The rest of the page was read for lines the change makes stale, the **In short** line and the traps among them.

Code read in the worktree: `wslib/merge.py` (`review_gate`, `merge`, `ready`, `parse_oids`), `wslib/mark.py` (`gate`, `run_from_base`), `wslib/runner.py` (the `review` subcommands), `parts/review_gate.py` and its cases, `.github/workflows/ci.yml`; and `wslib/runner.py` at main, 434f429. Plan: section "L3", criteria 37 to 40. Pages read beside it: `AGENTS.md`, `README.md`, `docs/playbooks/review-orchestrator.md` ("The mark"), `docs/playbooks/git-host-operations.md`.

Run: `merge.review_gate` against base 434f429 and head 840689b; `review_gate`'s `decide` on `gh pr ready 5` and `gh pr merge 5`; `python3 -m unittest tests.test_review_mark tests.test_merge`, 117 tests OK; `python3 ws.py check`, exit 0, whose `rules` check reads the rules table's tags. Verified.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "The path for a machinery change", step 6, and the paragraph on `python3 ws.py merge NUMBER` | Blocking. Both commands run `ws.py review gate` with the engine as the pull request's base commit holds it. A base from before L3 has no `review gate` subcommand. This slice's own pull request is based on main at 434f429, and so is any branch stacked on a base from before L3. For each, `ws.py ready` and `ws.py merge` refuse every time and print only argparse's usage error. `merge.review_gate` adds its line "a person publishes or merges this pull request after its own review" only when no output line holds the word "review", and the usage line does. So an agent following step 6 for this very change runs a command that fails and names no way on. The page should say that a pull request whose base predates the gate is published and merged by a person, and the fallback test in `wslib/merge.py` should not match the usage line. Verified, run: `merge.review_gate('.', 434f429…, 840689b…)` returned "usage: ws.py review [-h] {round,collect,status,cap} ..." and "invalid choice: 'gate'". Read: `wslib/runner.py` at 434f429 has no `gate`, `mark` or `accept` subcommand under `review`. | fixed: `ws.py ready` and `ws.py merge` now say, on a base whose engine has no review gate, that a person publishes and merges (a test covers it); step 6 says so, this slice's own pull request included |
| 2 | contradiction | "The path for a machinery change", step 5 | Not blocking. The step says "CI runs on three systems at each push." At this commit CI's push trigger is main only, and a branch push starts no run. The push trigger on every branch is in the later workflow change a person pushes. Until then, CI first runs on the branch when its draft pull request opens. An agent that waits for a run after pushing the branch waits for nothing. The step should say the push trigger is pending, or say CI runs once the draft opens. Verified, read: `.github/workflows/ci.yml` has `push: branches: [main]` and `pull_request`. | fixed: step 5 says CI runs on the pull request, and that a run at each push comes with the workflow change a person merges after slice L3 |
| 3 | trigger | The **In short** line | Not blocking. It still says a machinery change "merges only after CI passes on Linux, macOS and Windows". Steps 5 and 6 now also require a review and a mark at the pushed tip, which `review_gate`, `ws.py ready` and `ws.py merge` enforce. A session that reads the **In short** line to plan the work budgets no review round. Verified, read. | fixed: the In short line says a machinery change is reviewed and marked before it merges |

## Checked with no finding

- enforcement: the new tags name real cases. `review_gate#gh pr merge 5 is refused in favor of ws.py merge` and `review_gate#gh pr ready is refused in favor of ws.py ready` are in `parts/review_gate.cases.json`, and `ws.py check`'s `rules` check passed. `ws.py ready` refuses a range that changes `.github/workflows/`, through `gate` with `publishing`. `ws.py merge` refuses a head this clone does not hold, saying to fetch, as the paragraph says. Verified, run and read.
- placement: steps 5 and 6 summarize the gate and link "The mark" in the review orchestrator for the order of collect, commit, mark and push. The rules table holds rules only. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M4`. Verified, read.

## Re-check

A fresh session at the driver tier re-checked the page on 2026-11-30, at f34e739, where the fix round is committed: the page as `git diff 434f429 f34e739 -- docs/changing-the-machinery.md` changes it, and the code fixes of 1e9765a. Code read at f34e739: `wslib/merge.py` (`review_gate`, `ready`), `.github/workflows/ci.yml`. Run: `merge.review_gate('.', '434f429', 'f34e739')`; `python3 -m unittest tests.test_review_mark tests.test_merge tests.test_review_gate_run tests.test_review_collect`, 194 tests OK; `python3 ws.py check`, exit 0.

| # | Verdict | Evidence |
|---|---|---|
| 1 | Settled. | `merge.review_gate('.', '434f429', 'f34e739')` now returns one line: "the base's engine at 434f429 has no review gate it can run (exit 2), as on a base from before M4 slice L3, so a person publishes and merges this pull request after its own review". The test is on the exit code or "invalid choice", not on the word "review". `tests/test_review_mark.py` holds the case ("has no review gate it can run"). Step 6 says so, this slice's pull request included. Verified, run and read. |
| 2 | Settled. | Step 5 says CI runs on the pull request, and that a run at each push of any branch comes with the workflow change a person merges after slice L3. `ci.yml` still has `push: branches: [main]` and `pull_request`. Verified, read. |
| 3 | Settled. | The **In short** line says a machinery change "is reviewed and marked" before it merges. Verified, read. |

What a fix broke: nothing found. Step 6's new sentences match what `review_gate` and `ready` in `wslib/merge.py` print, including `ready`'s line "ws.py ready does not read CI: run it only once every required check has passed". Verified, read.

What the first reading missed: nothing found.

## Re-check 2

A fresh session at the worker tier re-checked the page on 2026-11-30, at 108e228, after fix round 2. The round left the page unchanged (`git diff f34e739 108e228 -- docs/changing-the-machinery.md` is empty), so this re-check asks whether its code, 94677c1, made the page false. The first re-check raised no finding on this page. Code read at 108e228: `review_gate` in `wslib/merge.py`, which now says a person merges only on "invalid choice" and reports any other failure as the engine said it. Run: `merge.review_gate('.', '434f429', '108e228')`; the full before-shell chain on `gh pr create --draft --base main --head m4/l3 --title x --body y`; `python3 -m unittest tests.test_review_mark tests.test_merge tests.test_review_gate_run tests.test_review_collect tests.test_core`, 440 tests OK; `python3 ws.py check`, exit 0.

| # | Verdict | Evidence |
|---|---|---|
| — | No finding to re-check. | Step 6's sentence "On a base from before slice L3, whose engine has no review gate, both refuse and say a person publishes and merges; so does this slice's own pull request" still holds: `merge.review_gate('.', '434f429', '108e228')` returns "the base's engine at 434f429 has no review gate, as on a base from before M4 slice L3, so a person publishes and merges this pull request after its own review". The page does not say what happens on another failure of the base's engine, so the new message makes nothing false. Verified, run and read. |

What a fix broke: nothing found.

What the first reading missed: nothing found.

Author's disposition of re-check 2, in fix round 3: nothing left to settle: every item of re-check 2 on this page reads settled.

## Re-check 3

A fresh session at the driver tier re-checked the page on 2026-11-30, at b3acd7d, after fix round 3. The round left the page unchanged (`git diff 108e228 b3acd7d -- docs/changing-the-machinery.md` is empty), so this re-check asks whether its code, 81b5e8a, made the page false. Re-check 2 left nothing to settle. 81b5e8a does not change `wslib/merge.py`. Run: `merge.review_gate('.', '434f429', 'b3acd7d')`; the full before-shell chain on `gh pr create --draft --base main --head m4/l3 --title x --body y` and `gh pr ready 5`; `python3 -m unittest discover -b tests`, 1107 tests OK; `python3 ws.py check`, exit 0.

| # | Verdict | Evidence |
|---|---|---|
| — | No item to re-check. | Step 6's sentence on a base whose engine has no review gate still holds: `merge.review_gate('.', '434f429', 'b3acd7d')` returns "the base's engine at 434f429 has no review gate, as on a base from before M4 slice L3, so a person publishes and merges this pull request after its own review". The chain refuses the draft on this branch, whose pushed tip reads `none`, and refuses `gh pr ready 5` with "Refused by review_gate". Verified, run. |

What a fix broke: nothing found.

What the first reading missed: nothing found.

Author's disposition of re-check 3, at the settle: nothing left to settle: every item of re-check 3 on this page reads settled.
