---
kind: record
last-reviewed: 2026-12-07
covers: docs/decisions/0023-the-merge-policy.md
reviewed-at: 02aedf0, with the uncommitted change of the M4 slice L6 author
---

# Instruction review: docs/decisions/0023-the-merge-policy.md

This records the instruction review of M4 slice L6's round-2 change to decision 0023, for its author and whoever settles its findings.

**In short:** 3 findings, none blocking: 3 contradiction.

## Scope

In scope: the uncommitted diff against 02aedf0 to this page, in `.dispatch/change.diff`. Under "Decision" it changes "No entry means `person`" and "The hook reads one repository". Under "What it gave up" it adds "Three spellings get past the hook" and "A pull request whose base is from before this slice is a person's to publish and merge". The rest of the page was read for agreement with those bullets.

Read beside it: `AGENTS.md`, `INDEX.md`, `README.md`'s Limits, `docs/changing-the-machinery.md`, `docs/layout.md`, `docs/templates/decision-record.md`, `docs/records/defects.md`. Code read at 02aedf0: `wslib/policy.py`, `wslib/merge.py` (`merge_policy`, `review_gate`, `merge`, `ready`), `wslib/mark.py` (`gate`, `_teach_back`), `wslib/wscalls.py`, `parts/review_gate.py` (`_ws`, `_here`, `_command`, `_merges`), and the case names in `parts/review_gate.cases.json` and test names in `tests/test_merge_policy.py`. The reviewer had no shell and ran no command, test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "What it gave up": "Three spellings get past the hook"; "Options rejected": "Refusing an agent's `ws.py merge` by the hook alone" | Not blocking. The new bullet says three spellings get past the hook and lists them with "They are". "Options rejected" names a fourth way: the hook "does not see `ws.py` behind a runner its parser does not read, such as `uv run`". The code agrees with the second: `wscalls.starter` finds `ws.py` only as the program or as the script a Python or a shell runs. Say the three are in addition to that, or drop the count. Verified, read: both bullets, `wslib/wscalls.py` `starter`, `parts/review_gate.py` `_ws`. | fixed: the bullet says some spellings, and that the three are beside the runners the last rejected option names |
| 2 | contradiction | "Decision": "The hook reads one repository" | Not blocking. The bullet now says "Any other `ws.py` the hook can place reads as `person`", which implies that one it cannot place does not. The hook refuses that one too: when git lists no working copy, `_here` answers false and `_merges` refuses before it reads the policy, whatever the policy says. The case "ws.py merge where no working copy could be listed is refused" holds it. What gets past is a `ws.py` the hook does not recognize on the line, or a launcher it places without its argument, not one it fails to place. Say "any other `ws.py` the hook finds on the line", with the launcher's argument as the exception. Verified, read: `parts/review_gate.py` `_here` and `_merges`, the case's name. | fixed: the bullet says any other `ws.py` it finds on the line; the launcher's argument is the exception "What it gave up" names |
| 3 | contradiction | The bullets the change edits or adds, against the decision record template, "How a record changes" | Not blocking. The record is `status: accepted`, dated 2026-12-05. The template and [layout](../../layout.md#the-opening) say an accepted record is frozen and changes only by a dated amendment, which may sit in the list item it adds as `amended YYYY-MM-DD by <who>`. This change edits two Decision bullets in place and adds two more with no such mark. The first new bullet dates the maintainer's acceptance in its prose, which is a decision later than the record's own date; the others carry no date. Neither page exempts a record that has not reached main. Mark the changes as an amendment of 2026-12-07, or, if a record may be edited freely until its own pull request merges, have the template say so. No check judges this, as the template says. Verified, read: this page's front matter, the diff, both pages. That the record has not reached main is inferred from its own bullet on the pull request that adds the policy. | fixed: each new statement is marked as amended 2026-12-07, by the maintainer or the slice's builder; the reworded sentence in "The hook reads one repository" states the same rule |

## Checked with no finding

- step: the bullets ask no step of an agent beyond who publishes and merges, and their facts hold. Two entries that disagree, and a manifest the commands cannot read, each read as `person` (`policy.read`, `merge.merge_policy`). On a base from before this slice, `merge_policy` finds no entry and reads `person`, and `ws.py ready` gets "unrecognized arguments: --ready" from the base's engine and says a person publishes. The link to the README's limits resolves. Verified, read.
- trigger: the title and the **In short** line are unchanged and still true. The missing `INDEX.md` row is in the record `2026-12-05-l6-0023-the-merge-policy.md`, queued for slice Z. Verified, read.
- enforcement: tests hold the new Decision cases, `test_two_entries_for_one_repository_that_disagree_read_as_person_in_either_order` and `test_a_manifest_that_cannot_be_read_reads_as_person`, and `test_a_base_engine_with_no_merge_policy_says_a_person_publishes` holds the publish half of the older-base bullet. Verified, read: the first test's body, the others' names.
- placement: an accepted miss and its reason belong under "What it gave up", and the examples stay in the README's limits, which the bullet links. Verified, read.
- eval-case: the change asks no new behavior of an agent that the hook or the commands do not hold. Verified, read.
