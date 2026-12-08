---
kind: record
last-reviewed: 2026-12-08
covers: docs/changing-the-machinery.md
reviewed-at: fc38ad7
---

# Instruction review: docs/changing-the-machinery.md

This records the instruction review of changing the machinery as M4 slice L6 joins main at ea5fdb1, for the slice's author.

**In short:** 1 finding, blocking: 1 contradiction.

## Scope

In scope: the diff against ea5fdb1 to this page, in `.dispatch/change.diff`. It changes:

- step 6 of "The path for a machinery change": a base from before slice L6, and the merge policy as what decides who publishes and merges;
- the paragraph on `python3 ws.py merge NUMBER`: both commits must be in the clone;
- the rules row on `python3 ws.py ready NUMBER`, with a new case tag.

The rest of the page was read for lines that disagree with these.

Read beside it: `AGENTS.md`, `INDEX.md`, `README.md`, decision 0023, `docs/parts.md`, `docs/procedure-endings.md`, `docs/playbooks/review-orchestrator.md`, `docs/playbooks/git-host-operations.md`, the paragraph of M4's plan on the gate at publish and merge, the defect register's rows on slice L6, and the page's earlier records `2026-12-05-l6-changing-the-machinery.md` and `2026-12-07-l6r2-changing-the-machinery.md`. Code read: `wslib/merge.py`, `wslib/mark.py` (`needing`, `teach_back`, `gate`, `_teach_back`, `run_from_base`), `wslib/policy.py` in the diff, `wslib/review.py` (`not_a_person`), `parts/review_gate.py`, the case names in `parts/review_gate.cases.json` and `parts/outward_write.cases.json`, the test names in `tests/test_merge_policy.py`, and the `review_gate` entry of `workspace.json`.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "The path for a machinery change", step 6 | Blocking. The step now says that who publishes and merges is the repository's merge policy, and "Here it is `agent`, so an agent may publish and merge". It names as a person's only a range that changes `.github/workflows/` and a base from before slice L3 or L6. Other pages name one more. Git-host operations says a pull request that changes "the engine the checks load is a person's to publish and merge", and gives only what is left to the merge policy. The review orchestrator's "The gate" says such a pull request "is merged by a person who has read it". The README's limits say the same, "or from a working copy on main". This page is where a change to `ws.py` or `wslib/` is sent, and both of those pages' readers are sent here for the commands. So an agent that follows step 6 publishes and merges an engine change with no person. No command stops it: `gate` refuses a workflow change and a head with no mark, and `merge_policy` reads `agent`. Name the engine beside `.github/workflows/`, say that neither command refuses it, and link the README's limits. Settle the README's "or from a working copy on main" at the same time, since the other two pages leave it out. The gap is older than this slice: the sentence it replaces also let an agent merge with no such exception. Verified, read: step 6, the three other pages, `gate`, `review_gate` in `wslib/merge.py`. Inferred: that an engine change with a mark and green CI merges for an agent; not run. | fixed in this merge: step 6 gives a change to the engine to a person, says neither command refuses it, and links git-host operations, whose rule it is. The README's "or from a working copy on main" is left as it is: whether an agent may merge an engine change from there is the maintainer's decision, and the question is parked for them |

## Checked with no finding

- step: the commands, `merge_policy` and decision 0023 exist. `review_gate` in `wslib/merge.py` refuses when the clone lacks the head or the base, and names `git fetch origin`, so "fetch first" can be followed. On a base from before slice L6, `merge_policy` finds no entry and reads `person`, and the base's engine does not know `--ready`, as step 6 says. Verified, read.
- trigger: the purpose line, the **In short** line and the headings are unchanged and still cover publishing and merging. Verified, read. `INDEX.md` has no row that leads to the merge policy; the defect register holds that for slice Z, since an edit to the index needs an eval run.
- enforcement: each tag on the two rules rows about publishing and merging names a case that exists, the new one on a repository with no `merge_policy` entry included. The teach-back refusal, which no hook case shows, is tagged `prose` and has tests in `tests/test_merge_policy.py`. Verified, read. Inferred: the cases and tests pass; not run.
- placement: the policy is stated in the step that gives the two commands, and decision 0023 holds the reasons. The diff restates no rule of `docs/procedure-endings.md`, which links this page for a machinery branch. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M4`. Verified, read.
