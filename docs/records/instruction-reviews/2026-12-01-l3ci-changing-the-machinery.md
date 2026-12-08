---
kind: record
last-reviewed: 2026-12-01
covers: docs/changing-the-machinery.md
reviewed-at: 8c69637, with the uncommitted change of the m4/l3-ci author
---

# Instruction review: docs/changing-the-machinery.md

This records the instruction review of the m4/l3-ci branch's change to the machinery page, for its author and whoever works down it.

**In short:** no findings.

## Scope

In scope: the uncommitted diff against 8c69637 to this page, which is the second sentence of step 5 of "The path for a machinery change". The whole page was read for lines the change makes stale: steps 5 and 6, the paragraph on `python3 ws.py merge NUMBER`, the paragraph on the branch rule's five CI jobs, the rules table and the traps.

Code read at 8c69637: `.github/workflows/ci.yml` (its triggers, the concurrency group, the matrix and the three pull-request steps), `wslib/mark.py` (`gate`), `wslib/runner.py` (`first_push_base`), `wslib/base_grade.py`. Pages read beside it: `AGENTS.md`, `README.md` ("Limits"), `docs/playbooks/review-orchestrator.md` ("The mark"), `evals/README.md` ("The gate").

Run: `mark.gate('.', 'main', '8c69637')` with and without `publishing`; `python3 -m unittest -b tests.test_base_grade`, 7 tests OK.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: step 5's "CI runs on three systems at each push of any branch, and again on the pull request, where it first runs the review gate with the engine as the base commit holds it" matches `ci.yml`: `push: branches: ["**"]`, `pull_request`, three operating systems, and on a pull request an unpack of the base's `ws.py` and `wslib/` then `ws.py review gate` from that engine, before any other step that runs code. Step 6's "Only the pull request's own CI run counts: a run that a push ... started on the same commit does not" still holds and now matters more; the concurrency group gives each pull request run a group of its own, so a later push cannot cancel the run `ws.py merge` reads. The five jobs the branch rule requires are still the matrix's five. The rules row on `evals/grade.py`, "CI's check against the pull request's base holds that", stays true, since `eval_record` still runs in CI. Verified, read.
- step: the page's commands are unchanged and exist. A pull request whose gate step fails skips the later steps, and step 6 already says to merge only once CI is green. Verified, read and run (`mark.gate` without `publishing` returns 1 on this branch, whose tip reads `none`).
- trigger: the change touches no purpose line, **In short** line or index row; the **In short** line's "reviewed and marked, and merges only after CI passes" still describes the path. Verified, read.
- enforcement: the changed sentence states what CI does, not a new must. Verified, read.
- placement: the sentence links the review orchestrator for the mark and does not restate procedure endings. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M4`. Verified, read.
