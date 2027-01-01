---
kind: record
last-reviewed: 2026-12-09
covers: docs/changing-the-machinery.md
reviewed-at: 4f0a87a, with the uncommitted change of the H1 join's author
---

# Instruction review: docs/changing-the-machinery.md

This records the instruction review of changing the machinery as the H1 join brings in slice L6's merge policy, for its author.

**In short:** 3 findings, none blocking: 1 contradiction, 1 enforcement, 1 placement.

## Scope

In scope: the page's change since the base commit `4f0a87a`. That is step 6 of "The path for a machinery change", the paragraph on `python3 ws.py merge NUMBER` after it, and the `ws.py ready` row of "Rules". The rest of the page was read for statements the change makes false.

Read beside it: `AGENTS.md`, `INDEX.md`, the change in `.dispatch/change.diff`, `README.md` as changed, `docs/decisions/0004-the-hook-contract.md` as changed, `docs/parts.md` as changed, `docs/playbooks/git-host-operations.md` up to its steps, `docs/templates/decision-record.md` in part, the L6 section and criteria 44 and 45 of the M4 plan, `workspace.json`, `wslib/merge.py` in part, and `parts/review_gate.cases.json` by search. The other pages the contract and the index link to were not opened.

The folder holds the branch's commit, not the join. Main's newer files are not in it: decision 0023, `wslib/policy.py`, L6's `review_gate` and its cases, and the manifest's `merge_policy` entry. Claims that rest on them are marked inferred. The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "The path for a machinery change", step 6, "read from the base commit", against the README's Limits bullet "The merge policy's hook reads the working copy's manifest" | Not blocking. Step 6 says the merge policy is "the `merge_policy` of the `review_gate` entry in workspace.json, read from the base commit", and in the same step that `review_gate` refuses an agent's commands. The README says `review_gate` reads the policy from the manifest of the working copy it runs in, and only `ws.py merge` reads it at the base. So on a branch that changes the `merge_policy` entry, the hook and the command judge by different policies, and step 6 does not say so: the exception is not labelled. An agent on such a branch in this repository can meet a hook refusal that step 6 says should not happen. Verified: both texts. Inferred: the code, which is not in this folder. Suggested: "read from the base commit by `ws.py ready` and `ws.py merge`, and from the working copy's manifest by `review_gate`, as the README's limits say". | deferred: defect register row "`README.md`, `docs/changing-the-machinery.md` and decision 0004: the merge policy's wording" |
| 2 | enforcement | "The path for a machinery change", step 6, "One that changes the engine the checks load, `ws.py` or `wslib/`, is a person's to publish and merge too", against "Rules" | Not blocking. The change adds a rule, that a pull request changing `ws.py` or `wslib/` is a person's to publish and merge, and says that neither command refuses it. The Rules table has no row for it, so `python3 ws.py rules` does not list it and no `prose` tag records that nothing enforces it. The `.github/workflows/` rule beside it has a row, as part of the `ws.py ready` row. Git-host operations states the same rule and has no row for it either. Verified: the Rules table on this page and on git-host operations. Suggested: a row "A pull request that changes `.github/workflows/`, `ws.py` or `wslib/` is published and merged by a person. `ws.py ready` and `ws.py merge` refuse the first and not the others." tagged `prose`. | deferred: defect register row "`README.md`, `docs/changing-the-machinery.md` and decision 0004: the merge policy's wording" |
| 3 | placement | "The path for a machinery change", step 6 | Not blocking. Step 6 now holds about 400 words in one numbered step, and much of it is not something an agent at that step acts on. "On a base from before slice L6 ... so slice L6's own pull request is a person's" describes a pull request that has merged; a base now is main, which holds L6. "After that, an agent may publish there with a passed teach-back mark, and a person merges from a terminal" describes the rule after slice Z. The account of the merge policy, its default and its future is decision 0023's to hold. `INDEX.md` routes "Merge a pull request" to this step, so every agent that merges reads all of it to find the two commands and the cases left to a person. Verified: the step and the index row. Suggested: keep the commands, the cases left to a person, the policy's one-line rule with its link to decision 0023, and the red-run rule; move the history of the bases before L3 and L6, and the rule after slice Z, to decision 0023. | deferred: defect register row "`README.md`, `docs/changing-the-machinery.md` and decision 0004: the merge policy's wording" |

## Checked with no finding

- step: the commands the step names exist: `ready` and `merge` in `wslib/merge.py`, which `ws.py ready` and `ws.py merge` start. The changed "both commits must be in this clone, so fetch first" fits the gate, which checks that the clone holds the head and unpacks the engine at the base with `git archive` (verified: `review_gate` in `wslib/merge.py`, and `git archive` of the base in `wslib/mark.py`). The step says what happens in a `person` repository: an agent's `ws.py merge` is refused, and a person publishes and merges. Verified, by reading. That this repository's entry is `agent` could not be read: `workspace.json` in this folder has no `merge_policy` key. Inferred, from the plan's L6 section, which says this repository's entry is `agent`.
- trigger: the page's purpose line and **In short** line are unchanged and still fit. Verified.
- eval-case: the page is unproven, with `prove-by: M4`. Verified.

Also checked:

- **The contract.** "Until M4's slice Z names the merge policy in the contract, the contract's rule holds there: a person publishes and merges" agrees with `AGENTS.md`, which lets agents publish and merge in this repository and leaves it to a person in a team's workspace. Verified.
- **Git-host operations.** Step 6's sentence on an engine change agrees with that page's "A pull request that changes `.github/workflows/` or the engine the checks load is a person's to publish and merge". Verified. The README's older sentence on the same pull request does not; that finding is in the README's record of this date.
- **The plan.** The `person` rule after slice Z, an agent publishing with a passed teach-back mark and a person merging, matches the plan's L6 section. Verified.
- **The new rule tag.** `review_gate#ws.py merge where the repository has no merge_policy entry is refused` is not in `parts/review_gate.cases.json` in this folder, since L6's cases are main's. Inferred that the join brings it; the `rules` check fails the commit if it does not.
- **The review date.** `last-reviewed: 2026-11-30` is within the age the `page_kinds` check allows, as the README's "Review dates run out" says. Inferred: the limit was not read in the part.
