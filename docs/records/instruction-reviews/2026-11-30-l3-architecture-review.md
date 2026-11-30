---
kind: record
last-reviewed: 2026-11-30
covers: docs/playbooks/architecture-review.md
reviewed-at: f34e739, with the uncommitted change of the L3 builder
---

# Instruction review: docs/playbooks/architecture-review.md

This records the instruction review of M4 slice L3's change to architecture review, for its author and whoever works down it.

**In short:** 2 findings, none blocking: 1 enforcement, 1 step.

## Scope

In scope: the uncommitted diff against f34e739 to this page, `git diff -- docs/playbooks/architecture-review.md`. It changes step 3's last sentence: when nothing is committed, the dispatch record is left uncommitted and named in the report, instead of deleted, since the guards refuse a deletion of the review's records. The rest of the page was read whole for lines slice L3 makes stale: "When it runs", steps 6, 7 and 9, and the Rules table.

Code read at f34e739: `parts/review_gate.py` (the records refusals, `OWN_COMMANDS`), `wslib/dispatch.py` (`branch_of`, `folder`, the ledger call), `wslib/collect.py` (`REVIEWED`), `wslib/mark.py` (`refusals`, the dispatch-record check), `wslib/templates/architecture-review.txt` (`cap: no`). Plan: `docs/plans/m4-fail-closed-guards-review-loop-and-evals.md`, section "L3", criteria 37 to 40. Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/review-orchestrator.md` (steps 3, 6 and 11, "The round" and "The mark"), `docs/procedure-endings.md` ("Off main").

Run: the full before-shell chain, `bash wslib/launch.sh ws.py hook before-shell --tool claude-code`, on each command line named below; `python3 ws.py dispatch --help`; `python3 ws.py check` with the change in the worktree, exit 0 with one unrelated `eval_record` warning on `fix-a-bug.md`. Verified.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | enforcement | "Steps", step 3, the new last sentence | Not blocking. The step gives as its reason that "the guards refuse a deletion of the review's records". That holds only for a path at or under `docs/records/reviews/`. The full chain refuses `rm -r`, `rm -rf`, `git rm -r` and `git clean -fd` of `docs/records/reviews/dispatches/pr-61`, `mv` of a branch's dispatch folder, and `rm -rf docs/records/reviews`. It passes `rm -rf docs/records`, `rm -rf docs`, `git clean -fd`, `git clean -fd docs/records` and `git stash push -u -m tag`, each exit 0. Each of these removes an uncommitted dispatch record, which is exactly what this step now leaves behind. Either `review_gate` refuses a write to a folder that holds the records, or the page drops the reason and the README's limits name the gap. The gap itself is recorded in the README record's re-check. Verified, run. | fixed: step 3 now says the guards refuse an agent's write to the records or to a folder that holds them, not every command that can remove them, as the README's limits say; `review_gate` now refuses `rm -rf docs/records` and `rm -rf docs` too |
| 2 | step | "Steps", step 3, the command, on the path of step 6 | Not blocking. The command names no `--branch`, so `ws.py dispatch` records the session in the folder of the branch checked out ("default: the branch checked out", from `python3 ws.py dispatch --help`). On someone else's pull request, step 6's case, that is the reviewer's own branch's folder, or `main`'s. Before this change the record was deleted after the report. Now it stays there uncommitted, beside the branch's own review records. The orchestrator's "The mark" step 2 tells the author to commit "the dispatch records with them, staged by name". The orchestrator's own step 6 adds `--branch pr-NUMBER` for someone else's pull request. Add the same here: on someone else's pull request, `--branch pr-NUMBER`. Verified: `dispatch --help`, `branch_of` and `folder` in `wslib/dispatch.py`, the orchestrator's step 6. Inferred: that an author stages the stray record with their own. It does not block a mark: `review mark` and `review collect` read only the templates in `REVIEWED`, which `architecture-review` is not in. Verified, read. | fixed: step 3 passes `--branch pr-NUMBER` on someone else's pull request, as the orchestrator's step 6 does |

## Checked with no finding

- contradiction: step 9 and the Rules row still say the review pushes nothing off main. The orchestrator now excepts the records and the mark that its mark's order pushes, but a review asked for alone writes no completion record and no mark, so nothing here is pushed for a mark. Step 7's `declined` needs only a reason a stranger could judge. The mark's rule for a declined architecture finding, a tracker key or an acceptance, applies to the orchestrator's findings record, which this standalone review does not write. Verified, read: `REVIEWED` in `wslib/collect.py`, `declined_without_basis` in `wslib/mark.py`.
- trigger: the purpose line, the **In short** line and "When it runs" are unchanged. The page does not claim that its review alone satisfies `review_gate`. A branch that needs the gate still goes through the orchestrator, and the gate's refusal names it: the chain refuses `gh pr create --draft --base main --head m4/l3 ...` and names `review round`, `review collect` and `review mark`. Verified, run.
- placement: the new reason restates a sentence of the orchestrator's "The round". It is not a rule that procedure endings states, so the restatement is no finding. Verified, read.
- eval-case: the page is `proof: unproven` with `prove-by: M6`. The change asks no new behavior: it drops a deletion. Verified, read.
- step, the rest of step 3: the edit ledger holds the dispatch record, since `wslib/dispatch.py` calls `ledgers.record` when it writes one. The template's `cap: no` means a session here counts against no branch's cap. Verified, read.

## Re-check 2

This record has no earlier re-check: its review, above, read the uncommitted change at f34e739, and this is the re-check after that review's fix round, headed as in the batch's other eight records. A fresh session at the worker tier re-checked it on 2026-11-30, at 108e228, all committed: the page as `git diff f34e739 108e228 -- docs/playbooks/architecture-review.md` changes it, step 3, and the code of 94677c1. Code read at 108e228: `ABOVE`, `_above` and `_writes_evidence` in `parts/review_gate.py`; `python3 ws.py dispatch --help`; the review orchestrator's step 6. Run: the full before-shell chain on each command line named below; `python3 ws.py check`, exit 0.

| # | Verdict | Evidence |
|---|---|---|
| 1 | Settled. | Step 3 now says "the guards refuse an agent's write to them or to a folder that holds them, though not every command that can remove them, as the README's limits say", and the README's bullet "A review mark is not signed" names `git clean -fd`, `git stash -u` and `rm -rf ~/.claude/projects`. The chain refuses `rm -rf docs/records`, `rm -rf docs` and `rm -rf docs/records/reviews`, as the disposition says, and passes `git clean -fd docs/records` and `rm -rf .`, which the step's own hedge covers. Verified, run and read. |
| 2 | Settled. | Step 3 now adds `--branch pr-NUMBER` on someone else's pull request, "as the review orchestrator's step 6 does". `ws.py dispatch --help` lists `--branch BRANCH`, "such as pr-61 for someone else's pull request", and the orchestrator's step 6 says "On someone else's pull request, add `--branch pr-NUMBER`". Verified, run and read. |

What a fix broke: nothing found. The link `review-orchestrator.md` resolves, and `ws.py check` passed. Verified, run.

What the first reading missed: nothing found.

Author's disposition of re-check 2, in fix round 3: nothing left to settle: every item of re-check 2 on this page reads settled.

## Re-check 3

A fresh session at the driver tier re-checked the page on 2026-11-30, at b3acd7d, after fix round 3. The round left the page unchanged (`git diff 108e228 b3acd7d -- docs/playbooks/architecture-review.md` is empty), so this re-check asks whether its code, 81b5e8a, made step 3 false. Re-check 2 left nothing to settle. Code read at b3acd7d: `_above`, `_tops` and `_writes_evidence` in `parts/review_gate.py`; `python3 ws.py dispatch --help`. Run: the full before-shell chain on each command line named below; `python3 ws.py check`, exit 0.

| # | Verdict | Evidence |
|---|---|---|
| — | No item to re-check. | Step 3 still holds. 81b5e8a narrows the refusal of a write to a folder that holds the records to the working copies of this repository, and step 3 speaks of this repository's records. In this worktree the chain refuses `rm -rf docs/records`, `rm -rf docs` and `rm -rf docs/records/reviews`, and passes `git clean -fd docs/records` and `rm -rf .`, which the step's hedge "though not every command that can remove them" covers. `ws.py dispatch --help` still lists `--branch BRANCH`, "such as pr-61 for someone else's pull request". Verified, run and read. |

What a fix broke: nothing found.

What the first reading missed: nothing found.

Author's disposition of re-check 3, at the settle: nothing left to settle: every item of re-check 3 on this page reads settled.
