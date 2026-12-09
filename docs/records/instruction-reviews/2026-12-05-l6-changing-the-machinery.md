---
kind: record
last-reviewed: 2026-12-05
covers: docs/changing-the-machinery.md
reviewed-at: 04c6800, with the uncommitted change of the M4 slice L6 author
---

# Instruction review: docs/changing-the-machinery.md

This records the instruction review of M4 slice L6's change to changing the machinery, for its author and whoever settles its findings.

**In short:** 2 findings, 1 blocking: 2 contradiction (1 blocking).

## Scope

In scope: the uncommitted diff against 04c6800 to this page. It adds the merge policy to step 6 of "The path for a machinery change", and to the rules table's row on `ws.py ready`, with a new case tag. The rest of the page was read for lines the change makes stale: step 5, the paragraph on `python3 ws.py merge NUMBER`, and the rules rows on merging.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/decisions/0023-the-merge-policy.md`, `docs/playbooks/git-host-operations.md`, `docs/procedure-endings.md`. Code read at 04c6800: `wslib/merge.py` (`review_gate`, `merge`, `ready`), `wslib/policy.py` (`at_commit`, `read`), `wslib/mark.py` (`gate`, `_teach_back`, `teach_back`), `wslib/review.py` (`not_a_person`), `parts/review_gate.py` (`_merges`), `parts/review_gate.cases.json`, `workspace.json`, and the names of the tests in `tests/test_merge_policy.py`. The reviewer had no shell and ran no test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "The path for a machinery change", step 6; the rules table, the row on `ws.py ready` | Blocking. Step 6 says that in a `person` repository "`ws.py ready` also needs a passed teach-back mark at the head, which slice L5 brings, so until then a person publishes", and the rules row says `ws.py ready` there "also refuses a head with no passed teach-back mark", under the rule "An agent publishes with `python3 ws.py ready NUMBER`". So once L5 lands, an agent following step 6 in a team's instance publishes. The contract says "in a team's workspace, a person publishes and merges", with no exception, and this change does not label one. Verified, read: `AGENTS.md`, step 6, the row. The fix is the contract's line or a labelled exception here; M4's plan queues a contract change naming the merge policy as criterion 49 (inferred from the plan's criteria list). | fixed: the page now says a person publishes and merges in a `person` repository until M4's slice Z names the merge policy in the contract (criterion 49), and that `ws.py ready`'s teach-back check is a gate there, not a permission; the rules row says the same |
| 2 | contradiction | "The path for a machinery change", step 6 | Not blocking. Step 6 says the policy is "read from the base commit" and "Here it is `agent`, so an agent may publish and merge". For a pull request whose base commit predates slice L6, its manifest has no `merge_policy`, so `policy.at_commit` reads `person` and `ws.py merge` refuses an agent through `not_a_person`; and the base's engine has no `--ready`, so `ws.py ready` refuses with "a person publishes this pull request after its own review". This slice's own pull request is such a one (inferred: main before 04c6800 has no `merge_policy`, since this commit adds it). The step names the like case for slice L3, "so does this slice's own pull request", but not this one, and "this slice" now reads as L6. Both refusals name the person, so nothing is written where it may not be. Verified, read: `wslib/merge.py` `review_gate`, the test name `test_a_base_engine_with_no_merge_policy_says_a_person_publishes`. | fixed: step 6 now says a base from before slice L6 reads `person`, so slice L6's own pull request is a person's |

## Checked with no finding

- step: every command and path the change names exists: `python3 ws.py ready NUMBER`, `python3 ws.py merge NUMBER`, the `merge_policy` of the `review_gate` entry in `workspace.json`, and decision 0023. The step's stop conditions are unchanged. Verified, read.
- trigger: the page's purpose line and **In short** are unchanged and still cover publishing and merging. Verified, read.
- enforcement: the rules row's new tag, `review_gate#ws.py merge where the repository has no merge_policy entry is refused`, names a case that exists and refuses an agent's `ws.py merge` with an empty config; the teach-back refusal, which no hook case can show, is tagged `prose` and held by `tests/test_merge_policy.py`. Verified, read: `parts/review_gate.cases.json`.
- placement: the policy is stated once on this page, in step 6 where the commands are given, and links decision 0023 for the rest. Verified, read.
- eval-case: the page is marked `proof: unproven`, `prove-by: M4`. Verified, read.
