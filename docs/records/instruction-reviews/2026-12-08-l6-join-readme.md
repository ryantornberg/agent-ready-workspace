---
kind: record
last-reviewed: 2026-12-08
covers: README.md
reviewed-at: fc38ad7
---

# Instruction review: README.md

This records the instruction review of the README as M4 slice L6 joins main at ea5fdb1, for the slice's author.

**In short:** 2 findings, none blocking: 1 contradiction, 1 enforcement.

## Scope

In scope: the diff against ea5fdb1 to this page, in `.dispatch/change.diff`. It adds the merge policy to the row of "What is checked, and by what" on draft pull requests, `ws.py ready` and `ws.py merge`. It adds two bullets under "Limits": "The merge policy's hook reads the working copy's manifest" and "Some spellings of an agent's `ws.py merge` get past the merge policy's hook". The rest of the page was read for lines that disagree with these, mainly the text slice L4 brought to main: the review mark row, and the bullets on the mark and on `person_only`.

Read beside it: `AGENTS.md`, `INDEX.md`, decision 0023, `docs/changing-the-machinery.md`, `docs/parts.md`, `docs/playbooks/review-orchestrator.md`, `docs/playbooks/git-host-operations.md`, the defect register's rows on slice L6 and on `not_a_person`, and the page's earlier records `2026-12-05-l6-readme.md`, `2026-12-07-l6r2-readme.md`, `2026-12-07-l6-merge-readme.md` and `2026-12-08-l4r3-readme.md`. Code read: `wslib/merge.py`, `wslib/mark.py` (`teach_back`, `gate`, `_teach_back`, `run_from_base`), `wslib/policy.py` in the diff, `wslib/review.py` (`not_a_person`), `wslib/wscalls.py`, `parts/review_gate.py`, the case names in `parts/review_gate.cases.json`, `kit/kit.json` and the `review_gate` entry of `workspace.json`.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | enforcement | "Limits": the two bullets on the merge policy's hook | Not blocking. The second bullet says that when a spelling gets past the hook, `ws.py merge`'s own check "still refuses a run that is not a person's at a terminal" in a `person` repository. The first says the command refuses itself when the marker variable is set or standard input is not a terminal, "as `ws.py review cap` does". Main now says, in the `person_only` bullet slice L4 changed, that on Windows the null device counts as a terminal. `ws.py merge` uses the same function, `not_a_person`, so on Windows a run with neither variable set and its standard input from the null device passes the command's check. With a spelling the hook misses, such as `uv run python3 ws.py merge 5`, nothing then tests who merges. The `person_only` bullet names this exception for its own commands, and these two bullets do not. The first bullet sends the reader there only for a line built to get past the checks. Add "but for the null device on Windows with neither variable set, as the bullet on `person_only` says". The defect register's row on `not_a_person` lists `ledger --close`, `review cap` and `review accept`, and could name `ws.py merge` too. Verified, read: the three bullets, `review_gate` in `wslib/merge.py`, `not_a_person`, the register's row, which cites a CI run on Windows. Inferred: that a merge there goes on to its other gates; not run. | fixed in this merge: the first bullet names the null device on Windows, and the second points to that bullet; the defect register's row on `not_a_person` names `ws.py merge` too |
| 2 | contradiction | "Use it for your own team", step 7 | Not blocking. The step calls `python3 ws.py merge NUMBER` "the way an agent merges". It is written for a team's copy, where the merge policy starts as `person`, and the row this change edits says an agent's `ws.py merge` is refused there. The contract also gives the merge to a person in a team's workspace. The refusal names the person, so nothing is merged, but the adopter is told the wrong thing about who merges. Say that a person merges with it from a terminal, or an agent where the policy is `agent`, and link decision 0023. This is finding 1 of `2026-12-07-l6-merge-readme.md`, which the author queued for the defect register; the register's row, which also names `kit/seed/README.md`, is still open, and the text is unchanged. Verified, read: step 7, the rules row, `AGENTS.md`, `kit/kit.json`, `_merges` in `parts/review_gate.py`, the register's row. | queued for the defect register, as before: the row on the adopter's step on the repository's GitHub settings, which the slice's third review round put there under the round rules |

## Checked with no finding

- step: the change asks no new step of an agent. The commands, the decision and the register it names exist, and the register holds a row for each of the three spellings a review found. `_here` places only the launcher word, `starter` does not take a computed script word for `ws.py`, and `_command` skips the word after `--root`, as the second bullet says. Verified, read.
- trigger: the page's opening and headings are unchanged, and each new bullet's bold lead names what it limits. The two bullets still sit next to each other after the join, so "the bullet above" points at the right one. Verified, read.
- placement: the policy sits on the row that already says who publishes and merges, and the known misses sit under "Limits". The README is not in the always-loaded layer. Verified, read.
- eval-case: the change asks no new behavior of an agent beyond what the contract, the hook and the two commands hold. Verified, read.
