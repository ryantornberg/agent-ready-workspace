---
kind: record
last-reviewed: 2026-12-07
covers: docs/changing-the-machinery.md
reviewed-at: 02aedf0, with the uncommitted change of the M4 slice L6 author
---

# Instruction review: docs/changing-the-machinery.md

This records the instruction review of M4 slice L6's round-2 change to changing the machinery, for its author and whoever settles its findings.

**In short:** no findings.

## Scope

In scope: the uncommitted diff against 02aedf0 to this page, in `.dispatch/change.diff`. It changes one clause of the paragraph on `python3 ws.py merge NUMBER`, under "The path for a machinery change": "the head must be in this clone" is now "both commits must be in this clone". Steps 5 and 6, the rest of that paragraph and the rules rows on publishing and merging were read for agreement with it.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/decisions/0023-the-merge-policy.md`. Code read at 02aedf0: `wslib/merge.py` (`review_gate`, `merge`, `ready`, `merge_policy`), `wslib/mark.py` (`gate`), and the test names in `tests/test_merge_policy.py`. The reviewer had no shell and ran no command, test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the clause matches the code. `review_gate` in `wslib/merge.py` refuses when the clone lacks the head, then when it lacks the base, before it reads the merge policy. Step 6's account of a base from before slice L6 agrees with decision 0023's new bullet on the same case. Verified, read.
- step: "fetch first" can be followed as written, and each refusal names the command, `git fetch origin`. `ws.py ready`, which step 6 runs first, needs both commits too, through the same function; the page says so only for the merge, but the refusal gives an agent the fix and changes nothing. Verified, read.
- trigger: the purpose line, the **In short** line and the headings are unchanged. Verified, read.
- enforcement: the command holds the clause itself, and `test_a_base_this_clone_does_not_hold_asks_for_a_fetch_not_a_person` covers the missing base. Verified, read: the code and the test's name.
- placement: the clause sits where the page describes what `ws.py merge` reads. Verified, read.
- eval-case: the page is marked `proof: unproven`, `prove-by: M4`. Verified, read.
