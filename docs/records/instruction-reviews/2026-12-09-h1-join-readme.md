---
kind: record
last-reviewed: 2026-12-09
covers: README.md
reviewed-at: 4f0a87a, with the uncommitted change of the H1 join's author
---

# Instruction review: README.md

This records the instruction review of the README as the H1 join brings in slice L6's merge policy, for its author.

**In short:** 2 findings, none blocking: 2 contradiction.

## Scope

In scope: the page's change since the base commit `4f0a87a`. That is the review gate's row under "What is checked, and by what", and two new bullets under "Limits": "The merge policy's hook reads the working copy's manifest" and "Some spellings of an agent's `ws.py merge` get past the merge policy's hook". The rest of the page was read for statements the change makes false, and for text that no longer fits beside it.

Read beside it: `AGENTS.md`, `INDEX.md`, the change in `.dispatch/change.diff`, `docs/changing-the-machinery.md`, `docs/decisions/0004-the-hook-contract.md`, `docs/parts.md`, `docs/playbooks/git-host-operations.md` up to its steps, `docs/playbooks/instruction-review.md`, the L6 section and criteria 44 and 45 of the M4 plan, `docs/records/defects.md` by search, `workspace.json`, `wslib/merge.py` in part, and `parts/review_gate.cases.json` by search. The other pages the contract and the index link to were not opened.

The folder holds the branch's commit, not the join. Main's newer files are not in it: decision 0023, `wslib/policy.py`, L6's `review_gate` and its cases, the manifest's `merge_policy` entry and the defect register's rows for the three spellings. Claims that rest on them are marked inferred. The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "Limits", the bullet "Some spellings of an agent's `ws.py merge` get past the merge policy's hook", its first sentence | Not blocking. The bullet says a runner the parser does not read, such as `uv run python3 ws.py merge 5`, gets past the hook "as the bullets below say of every shell guard". The bullets below say the opposite of a runner for the programs a guard judges. The one-rule bullet says "A program the parser does not read is read as one that may run its words: a judged program named among them is judged as that command, so `uv run git push -f origin main` is refused." Only the `person_only` bullet says that `ws.py` behind such a runner is not read, and says it of `ws.py` alone. The bullets below do say it of a script and an interpreter, every shell guard. A reader who takes "every shell guard" at its word expects `uv run git push -f origin main` to pass too. Verified: the three bullets as written. Suggested: "A runner the parser does not read, such as `uv run python3 ws.py merge 5`, gets past it, as the bullet on `person_only` says of that guard; a script and an interpreter do, as the bullets below say of every shell guard." | deferred: defect register row "`README.md`, `docs/changing-the-machinery.md` and decision 0004: the merge policy's wording" |
| 2 | contradiction | "Limits", the bullet "The engine that runs the gate is the base's only where the base runs it", its last sentence, against step 6 of `docs/changing-the-machinery.md` and "Which writes need a yes" in `docs/playbooks/git-host-operations.md` | Not blocking. The README says a pull request that changes the engine those checks load "is therefore merged by a person who has read it, or from a working copy on main". The second clause names no one, so it reads as a second route, open to an agent. Git-host operations says such a pull request "is a person's to publish and merge", and the changed step 6 now says the same and adds that neither command refuses it. The sentence is older than this change. The change makes the clash plain because step 6 now states the rule. Not blocking: the bullet describes a limit and gives no step, and the step an agent follows to merge, which `INDEX.md` routes to, states the stricter rule. Verified: the three texts and `INDEX.md`'s row "Merge a pull request". Suggested: "A pull request that changes the engine those checks load is therefore a person's to publish and merge, after they have read it, as changing the machinery (`docs/changing-the-machinery.md#the-path-for-a-machinery-change`) says." If a merge from a working copy on main is meant to stay open to a person, say "by a person, from a working copy on main". | deferred: defect register row "`README.md`, `docs/changing-the-machinery.md` and decision 0004: the merge policy's wording" |

## Checked with no finding

- step: the changed text gives no command for an agent to run. The commands it names, `python3 ws.py ready NUMBER` and `python3 ws.py merge NUMBER`, exist: `ready` and `merge` in `wslib/merge.py`. Verified.
- trigger: the page's opening and the "When" column of the changed row are unchanged and still fit: the gate acts before a shell command and at publish and merge. Verified.
- enforcement: the changed row names `review_gate`, `ws.py ready` and `ws.py merge` as what enforces it, and the new Limits bullets say what gets past each. That `ws.py merge` reads the policy at the base commit and checks the marker variable and a terminal, as `ws.py review cap` does, could not be read here: the L6 code is not in this folder. Inferred, from decision 0004's amendment and the plan's L6 section.
- placement: the row sits in the table of what is enforced, and the bullets under "Limits", where the page names every guard's misses. Verified.
- eval-case: the README is not a procedure, and the change asks no new behavior of an agent. Verified.

Also checked:

- **The contract.** The row's "a person publishes and merges until M4's slice Z changes the contract" agrees with `AGENTS.md`'s rule that in a team's workspace a person publishes and merges. Verified.
- **The teach-back wording.** The row's "`ws.py ready` refuses a head with no passed teach-back mark" and the bullet's "Before slice L5, `ws.py ready` reads no teach-back mark, so in a `person` repository it refuses every pull request" agree: before L5 no head has a passed mark. Verified, by reading both.
- **The three spellings.** The bullet counts three: the launcher given another `ws.py`, a computed path, and the word after `--root`. That is three. That the maintainer accepted them on 2026-12-07 and that the defect register holds each could not be read: `docs/records/defects.md` in this folder holds no row for them, since main's register is not in it. Inferred.
- **Decision 0023.** The row links it, and the file is not in this folder. Inferred that the join brings it, as main's L6 merge did.
