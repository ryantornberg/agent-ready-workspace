---
kind: record
last-reviewed: 2026-12-29
covers: README.md
reviewed-at: 21d4f8c, with the uncommitted change of the second H1 join's author
---

# Instruction review: README.md

This records the instruction review of the README as the second H1 join brings in main's newer text, for its author.

**In short:** 2 findings, none blocking: 2 contradiction.

## Scope

In scope: the page's change since the base commit `21d4f8c`. That is five rows under "What is checked, and by what" (the wrappers, the review mark, the new teach-back mark, the draft pull request with its merge policy, and the person-only commands), the new row for the teach-back page under "Proven and unproven pages", and six bullets under "Limits" (the merge policy's hook, the spellings that get past it, the unsigned review mark, the new teach-back mark bullet, a killed dispatch, and `person_only`). The rest of the page was read for statements the change makes false.

Read beside it: `AGENTS.md`, `INDEX.md`, the change in `.dispatch/change.diff`, the other changed pages, `docs/playbooks/review-orchestrator.md`, `docs/playbooks/git-host-operations.md`, decision 0023, the L5 and L6 sections and the change entries of the M4 plan, `docs/records/defects.md` in part, `workspace.json` in part, `wslib/mark.py` in part, `wslib/merge.py`, `wslib/wscalls.py`, `wslib/dispatch.py` in part, `parts/person_only.py`, `parts/review_gate.py` and `parts/wrappers.py`. The other pages the contract and the index link to were not opened.

The folder holds the branch's commit, not the join. Main's newer files are not in it: `docs/playbooks/teach-back.md`, decision 0024, `ws.py teach-back` and its tests, and the redesigned reading of `ws.py` in `wslib/wscalls.py`. Claims that rest on them are marked inferred. The session had no shell. "Verified" below means read or searched in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "Proven and unproven pages", the line under the table | Not blocking. The line says "Proven: 1. Unproven: 48." The change adds a row for `docs/playbooks/teach-back.md`, and the table now holds 49 unproven rows. The count line was not changed with it. No check found here counts the rows: `parts/proof.py` holds no text of the line. Verified: a search that counts the table's rows by state, and a search of `parts/proof.py`. Suggested: write 49, or drop the line, since the same fault was fixed at the join of 2026-12-08. | fixed: the line says 49, the count of the joined table's unproven rows |
| 2 | contradiction | "What is checked, and by what", the review mark's row, "a deferred blocker from any round, also needs the basis its decline would" | Not blocking. The row reads as if a blocker first reported in the marked round may be deferred, given a ticket or a sign-off. The review orchestrator's "The mark" says the opposite: such a row "passes only when it is declined", and "`open` or `deferred` stops the mark". The defect register's row on this gap also speaks of "a deferred blocker from an earlier round". The Limits bullet "A review mark is not signed" has the same width: it says a deferral of a blocker needs a sign-off or a ticket, and names no round. An author who follows the row defers a blocker, gets the sign-off, and is then refused. Verified: the row, the bullet, the orchestrator's text, the register row, and `refusals` in `wslib/mark.py` here, which refuses any disposition but a decline for a blocking row the marked round reported. Inferred: that main's newer `mark.py` keeps that refusal. Suggested: "a deferred blocker from an earlier round, also needs the basis its decline would; one the marked round reported cannot be deferred". | deferred: defect register row "`README.md`, the review mark's row, and `docs/orchestration.md`, "Fresh context for critics": two wordings from slice L5 and its follow-up" |

## Checked with no finding

- step: the changed text gives an agent no procedure. The commands it names other than `teach-back` exist: `ready` and `merge` in `wslib/merge.py`, and `ledger`, `review cap` and `review accept` as `parts/person_only.py` lists them. Verified. That `ws.py teach-back` exists is inferred.
- trigger: the page's opening and the changed rows' "When" cells fit what they describe. Verified, by reading.
- enforcement: each changed row names what holds it, and the Limits name what gets past. The hook's list of person-only commands holds all four the row names. Verified: `PERSON_ONLY` in `parts/person_only.py`. That a word given to a Python or a shell is read whatever its options, and that `xargs` words count as computed, is inferred: the older `wslib/wscalls.py` is in this folder.
- placement: the new row sits in the table of what is enforced, and the new bullet under "Limits". Verified.
- eval-case: the README is not a procedure, and the change asks no new behavior of an agent. Verified.

Also checked:

- **An engine change's merge.** The bullet "The engine that runs the gate is the base's only where the base runs it" allows a merge "from a working copy on main", and step 6 of `docs/changing-the-machinery.md` now allows an agent the same. The two agree. Verified, with the plan's change entry of 2026-12-08, Q155.
- **The spellings.** The bullet counts three the maintainer accepted: the folder `wslib/start.py` is given, a computed `ws.py`, and the word after `--root`. It then names two that are now refused. The count holds, and the `person_only` bullet agrees with it. Verified, by reading.
- **Already on record, not counted again.** The bullet on spellings still says a runner gets past the hook "as the bullets below say of every shell guard", which the one-rule bullet contradicts. The register holds it as "`README.md`, `docs/changing-the-machinery.md` and decision 0004: the merge policy's wording", open. Verified.
- **To confirm once the join is whole.** The links to `docs/playbooks/teach-back.md` and `docs/decisions/0024-teach-back.md` have no target in this folder. Decision 0023 here still lists a launcher given another repository's script among the spellings that get past the hook, and the bullet now says that one is refused. Inferred that main brings the pages and an amended decision 0023; the `links` check fails the commit if the pages are missing, and nothing checks the second.
- **Ctrl-C.** That it stops a single dispatch's session is inferred: `run_session` in `wslib/dispatch.py` here has no such handling, and the older bullet described that code.
