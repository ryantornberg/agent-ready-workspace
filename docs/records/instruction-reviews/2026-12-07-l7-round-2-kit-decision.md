---
kind: record
last-reviewed: 2026-12-07
covers: docs/decisions/0007-the-kit.md
reviewed-at: 5398e88, with the uncommitted change of the M4 slice L7 author
---

# Instruction review: docs/decisions/0007-the-kit.md

This records the instruction review of M4 slice L7's second fix round to decision 0007, the kit, for its author and whoever works down it.

**In short:** 2 findings, none blocking: 1 contradiction, 1 enforcement.

## Scope

In scope: the uncommitted diff against 5398e88 to this page, as `.dispatch/change.diff` holds it. It rewrites the end of the "Amended 2026-12-05, M4 slice L7" paragraph. The paragraph now covers an upgrade that removes or renames a procedure as well as one that brings a procedure. It names the check that fails in each case, the tombstone no check sees, and the reminder in the upgrade's report. The rest of the record was read for lines the change makes stale.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/adopt-the-workspace.md` as the author left it, `docs/lifecycle-map.md`, `docs/playbooks/instruction-review.md`, `docs/layout.md` "The opening" and "Archiving a page", `docs/templates/decision-record.md`, `kit/kit.json`'s rule for the map, `kit/seed/README.md` "The kit", `wslib/kit.py`, `parts/lifecycle_map.py`, `parts/links.py`, `parts/review_trailer.py`, `tests/test_kit.py`, `docs/records/defects.md`, and the earlier record `docs/records/instruction-reviews/2026-12-05-l7-fixes-kit-decision.md`.

This session had no shell, so it ran nothing. Each verified mark rests on reading the files named.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | The "Amended 2026-12-05" paragraph, its last sentence | Not blocking. The sentence used to be about the upgrade's commit ("That commit adds the row and names a review record"). It now reads "A commit that changes the map names a review record that covers it", which covers every commit. The instruction review lets a commit skip the record for a listed reason, such as `link or typo only` when only a link target changes, and `review_trailer` accepts that. So an instance that repoints a link in a commit of its own is told here that it needs a review, and there that it may not. Verified, read: the skip table in `docs/playbooks/instruction-review.md`; `REASONS` and `judge` in `parts/review_trailer.py`. The sentence does hold for an upgrade's commit that gives the kit's reason, since `_as_the_kit_wrote_it` fails a changed map no named record covers. Say "An upgrade's commit that changes the map". | fixed: the sentence is about an upgrade's commit that changes the map. |
| 2 | enforcement | The "Amended 2026-12-05" paragraph, "`lifecycle_map` fails the commit until it does" | Not blocking. The statement holds only where the instance's `workspace.json` uses the part. An instance made before this slice does not: the manifest is seeded, and `upgrade` changes only its `version`. `lifecycle_map` reaches such an instance as a new part that does not run until a person adds it. Its map was synced until then, and `upgrade` leaves a file that is now seeded as it was. So in the upgrade that brings this change, a procedure with no link passes the commit. Verified, read: `upgrade` and `_set_version` in `wslib/kit.py`. That such an instance exists, and that its commit passes, is inferred; nothing was run. The record says in "What it gave up" that a new part does not run by itself, and the upgrade's report names new parts, so a careful reader can work it out. Add "once the instance's manifest uses it". | fixed: the sentence adds that the check fails the commit once the instance's manifest uses it. |

## Checked with no finding

- step: each action names when it applies and where it lands, the upgrade's commit. `links` fails a map link whose file is gone, since its `skip` setting does not cover `docs/`. The tombstone case is right: `links` finds the file and `lifecycle_map` reads only the path, so neither fails. The map's reminder is the last line `upgrade` adds to its report, as the paragraph says. Verified, read: `parts/links.py`, `parts/lifecycle_map.py`, `workspace.json` and `wslib/kit.py`.
- trigger: the **In short** line sums up the classes and the lock, and the change leaves it true. INDEX.md's row for the kit still routes an upgrade here. Verified, read.
- placement: the class and its consequences sit in the amendment, and adopt the workspace links here for them. Verified, read.
- eval-case: a decision record carries no proof mark. The step it implies is on adopt the workspace, marked unproven with `prove-by: M5`. Verified, read.
- Also checked, under contradiction: the change edits a dated amendment in place, and an accepted record changes only by an amendment. The paragraph belongs to slice L7, whose branch is still in review, so this reads as finishing the amendment before it reaches main, not as rewriting a settled one. Inferred, from the branch's review records and commit subjects; main was not read.
