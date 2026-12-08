---
kind: record
last-reviewed: 2026-12-08
covers: docs/decisions/0004-the-hook-contract.md
reviewed-at: cd33433, with the uncommitted change of the H0b builder
---

# Instruction review: docs/decisions/0004-the-hook-contract.md

This records the instruction review of slice H0b's change to decision 0004, for its author and readers of the result.

**In short:** 1 finding, not blocking: 1 contradiction.

## Scope

In scope: the `no_stage_all` row of the table under "The exceptions", the one line the change edits. The rest of the record was read for statements on the eval's hashes and the stamp that the change makes false. Read beside it: `AGENTS.md`, `INDEX.md`, decision 0006 with its amendments, `docs/templates/decision-record.md`, `docs/layout.md`, `evals/README.md` as changed, `docs/changing-the-machinery.md`, `evals/run.py`, `evals/grade.py`, `parts/eval_record.py`, `AccessContractTests` in `tests/test_core.py`, and the record of slice H0a's review of this page.

The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "The exceptions", the `no_stage_all` row, against "How a record changes" in `docs/templates/decision-record.md` | Not blocking. The record is accepted, so it changes only by an amendment: a paragraph that starts `Amended YYYY-MM-DD, <who or which slice>:` and says what changed. The template lets a mark stand in the text instead only where the amendment extends a section, as in a list item it adds. This change rewrites a statement in a row that was there, "a new recording, then the stamp", and leaves only a second date in the row's mark. No paragraph of 2026-12-08 says what H0b changed, so a reader cannot tell which part of the row each date covers, or that the stamp after a recording was once needed. H0a's edit of the same row got both the mark and a paragraph, after its review found the same gap. Verified: the diff, the template, the record's list of amendments, and finding 2 of `2026-11-28-h0a-decision-0004.md`. Suggested: after the last amendment, "Amended 2026-12-08, M4 slice H0b: `run.py` writes the grader hash into each record it makes, so the `no_stage_all` row no longer asks for the stamp after a new recording." | fixed: an amendment paragraph of 2026-12-08 says what changed in the row. |

## Checked with no finding

- step: the row's new claim is true. `build_record` writes `grader_sha256` into every record, and `stamp` skips a record whose grader hash is current (verified: `evals/run.py` and `evals/grade.py`). The row names no command; the H0a amendment and the eval page give the stamp's.
- trigger: the **In short** line does not sum up the eval's hashes, so the change leaves it true. Verified.
- enforcement: the row adds no must or never. The change adds no name in backticks, so the test that reads the table's exceptions allows the part exactly what it did before (verified: the pattern in `AccessContractTests`). The `decisions` check asks for a date after "amended", which the row has (inferred from the template's account of the check).
- placement: the row already held this fact, and the eval page owns the procedure. Verified.
- eval-case: a decision record asks no behavior an eval case would cover. Verified.

Also checked, and true: the row agrees with decision 0006's amendment of 2026-12-07, with "a new recording needs no stamp" on the eval page and on changing the machinery, and with this record's own H0a amendment, which says nothing of a stamp after a recording. Verified.
