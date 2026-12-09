---
kind: record
last-reviewed: 2026-12-05
covers: docs/decisions/0023-the-merge-policy.md
reviewed-at: 04c6800, with the uncommitted change of the M4 slice L6 author
---

# Instruction review: docs/decisions/0023-the-merge-policy.md

This records the instruction review of decision 0023, new in M4 slice L6, for its author and whoever settles its findings.

**In short:** 3 findings, 1 blocking: 2 contradiction (1 blocking), 1 trigger.

## Scope

In scope: the whole page, which the change adds.

Read beside it: `AGENTS.md`, `INDEX.md`, the M4 plan's slice L6 text and criteria 44, 45 and 49 (`docs/plans/m4-fail-closed-guards-review-loop-and-evals.md`), `docs/decisions/0004-the-hook-contract.md`. Code read at 04c6800: `wslib/policy.py`, `wslib/merge.py` (`review_gate`, `merge`, `ready`, `repository`), `wslib/mark.py` (`teach_back`, `gate`, `_teach_back`), `wslib/review.py` (`not_a_person`), `parts/review_gate.py` (`_merges`), `parts/outward_write.py` where `pr ready` left the list, `parts/review_gate.cases.json`, `kit/kit.json`, `workspace.json`, `outward-repos.json`, and the names of the tests in `tests/test_merge_policy.py`. The reviewer had no shell and ran no test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "Decision": the `person` bullet; the **In short** line | Blocking. The decision says that in a `person` repository an agent "publishes one only with a passed teach-back mark at its head". The contract says, with no exception, "in a team's workspace, a person publishes and merges", and a team's instance is `person` by this decision's own default. The Context quotes the contract's line, but the Decision neither amends it, labels the exception, nor says when the contract changes; M4's plan places a contract change naming the merge policy under criterion 49 (inferred from the plan's criteria list). Every page that cites this decision repeats the gap. Before slice L5 no mark can pass, so no agent publishes yet (verified, read: `mark.teach_back`); after it, an agent that follows this decision publishes where the contract says a person does. Verified, read: `AGENTS.md`, this page. | fixed: the In short line and a new Decision bullet, "The contract's rule holds until slice Z", say a person publishes in a `person` repository until slice Z changes the contract (criterion 49) |
| 2 | contradiction | "What it gave up": "`ws.py merge` makes one more git call" | Not blocking. `ws.py merge` reads the policy through `policy.at_commit`, which makes three git calls: `git cat-file` for the manifest at the base, `git cat-file` for the tracked outward-write list at the base, and `git config` for the origin through `merge.repository`, which `merge` already ran once. Verified, read: `wslib/policy.py` `at_commit`, `_json_at`, `origin`. | fixed: the bullet now says three more git calls, and what each reads |
| 3 | trigger | No row in `INDEX.md` | Not blocking. `INDEX.md` has no row that leads to this decision: no topic for who publishes and merges, the merge policy or `merge_policy`, and no alias. An agent asked whether it may merge in an instance finds it only through a page that links it. The plan queues the `INDEX.md` rows of M4's new pages for slice Z (inferred from the plan's list of new pages), and decisions 0021 and 0022 have none either. Verified, read: `INDEX.md`. | queued for M4's slice Z: the plan queues the `INDEX.md` rows of M4's new pages there (criterion 49), and this slice does not edit `INDEX.md` |

## Checked with no finding

- step: each fact the decision states holds against the code: `merge_policy` in the `review_gate` entry, names matched without case or a trailing `.git`, no entry, a value that is neither word, a value that is not a map and no origin each read as `person`; the kit seeds an empty map; the commands read the base commit's manifest and tracked list, the hook the working copy's manifest and both lists; the hook reads the policy only for a `ws.py` at the top of a working copy of this repository; `ws.py merge` refuses itself through `not_a_person`; `teach_back` answers `none` until L5; `gh pr ready` is off `outward_write`'s allow list; and this repository's one entry matches the tracked list's one repository. Verified, read.
- enforcement: each refusal the decision states is held by a hook case or a named test: the hook's `ws.py merge` cases, including no entry, a `person` entry, a value that is neither word, an unlisted repository and no origin; and `tests/test_merge_policy.py`, including that the policy is the base's, the teach-back refusal, and the entries tied to the tracked list. Verified, read: the case and test names.
- placement: a decision record holds what was decided and why; the commands' steps stay on changing the machinery, which links here. Verified, read.
- eval-case: a decision record asks no behavior of an agent directly; the behavior it decides is held by the hook and the commands. Verified, read.
