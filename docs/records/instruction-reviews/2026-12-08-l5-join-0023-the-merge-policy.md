---
kind: record
last-reviewed: 2026-12-08
covers: docs/decisions/0023-the-merge-policy.md
reviewed-at: f4390e2
---

# Instruction review: docs/decisions/0023-the-merge-policy.md

This records the instruction review of decision 0023 as M4 slice L5 joins main at db61276, for the slice's author.

**In short:** 2 findings, none blocking: 1 contradiction, 1 enforcement.

## Scope

In scope: the diff against db61276 to this page, in `.dispatch/change.diff`. It changes three bullets: "Before slice L5, no teach-back mark was read" under "Decision", the first bullet of "What it gave up", and the first of "Revisiting". The rest of the record was read for agreement with them.

Read beside it: `AGENTS.md`, `INDEX.md`, the decision record template, layout, decision 0024, the teach-back playbook, slices L5 and L6 of M4's plan with its entries of 2026-12-08, and the open rows of `docs/records/defects.md` of that date. Code read: `wslib/mark.py` (`main_ref`, `teach_back`, `gate`, `_teach_back`), `wslib/teachback.py`, `wslib/merge.py`, `wslib/policy.py`, `TeachBackGateTests` in `tests/test_merge_policy.py`, and the diff of `tests/records/merge-policy-run.json`.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | The three changed bullets, against the decision record template, "How a record changes" | Not blocking. The record is `accepted` and main holds it, so by the template and layout it is frozen and changes only by a dated amendment. Two bullets do add one, in the right form. But the change also rewrites the accepted text around it: "no teach-back mark is read" became "was read", "until L5 writes the mark and reads it there" is gone, and so is the sentence that a person publishes "from GitHub or their own terminal". The "Revisiting" bullet, which said what would reopen the decision, is replaced by a "Done 2026-12-08" line that is not in the amendment form and names nobody. A reader can no longer see what was accepted on 2026-12-05 without git. Put the old sentences back and leave the amendments after them; under "Revisiting", keep the old line and add `Amended 2026-12-08 by M4 slice L5's builder:` with what was done. Verified, read: the diff, the template, layout's "The opening". | fixed: the accepted sentences are back word for word, and each change is a dated amendment after them |
| 2 | enforcement | "Decision": "Which manifest counts" and the bullet on `person`; the new amendment on the pull request's base commit | Not blocking. The record says the policy is read from the base commit "so a pull request cannot change its own policy", and that in a `person` repository `ws.py ready` publishes only with a passed mark. The new amendment adds that the teach-back, too, is taken from the base. Neither holds when the base is not main. An agent can push a branch whose manifest says `agent`, base the pull request on it, publish with no teach-back, then retarget to main. The defect register's first open row describes this, and M4's plan gives the fix to slice L5 (Q156). At f4390e2 the code has no such fix and the row is open: `ready` never reads which branch the base is, and `_teach_back` takes the policy from the base it is given. So the record states a guard that this route passes, and "What it gave up" does not name it. Fix the code in this slice, as the plan says, and amend the record to say which branch decides; or, until then, name the gap under "What it gave up". `ws.py merge` reads the policy at main after the retarget, so the merge is still refused. Verified, read: `ready` and `review_gate` in `wslib/merge.py`, `_teach_back`, the register's row, the plan's entry. Inferred: the whole route through GitHub; not run. | fixed in c7e236b, and "Which manifest counts" and "What it gave up" are amended in the commit after it |

## Checked with no finding

- step: the record asks no step of an agent. `teach_back` calls `read` in `wslib/teachback.py` with the base as main, as the amendment says, and the recorded run it names shows `ws.py ready` refused without the mark and allowed with it. Verified, read.
- trigger: the title and the **In short** line are unchanged and still true, so the amendment did not need to edit that line. Verified, read.
- placement: what the mark is and how it is read stays in decision 0024, which the amendment links. Verified, read.
- eval-case: the change asks no new behavior of an agent. Verified, read.
- Also checked under enforcement: `test_a_passed_mark_at_the_head_publishes`, `test_a_skip_does_not_publish` and `test_a_commit_on_a_local_main_the_base_does_not_hold_is_not_taken_for_main_s` hold the amendment's three claims. Verified, read. Inferred: they pass; not run.
