---
kind: record
last-reviewed: 2026-11-28
covers: docs/decisions/0004-the-hook-contract.md
reviewed-at: 0426275, with the uncommitted change of the L1 builder
---

# Instruction review: docs/decisions/0004-the-hook-contract.md

This records the instruction review of M4 slice L1's change to decision 0004, for its author and anyone adding a part that imports the engine.

**In short:** 2 findings, none blocking: 1 contradiction, 1 enforcement.

## Scope

In scope: the staged diff against 0426275, which adds the `dispatch_templates` row to the table under "The exceptions". Read with it: the **In short** line, the rule on what parts may import, the rest of the table and the dated amendments below it. Read beside it: `AGENTS.md`; `INDEX.md`; `docs/templates/decision-record.md`; `docs/parts.md`, with its staged change; the plan `docs/plans/m4-fail-closed-guards-review-loop-and-evals.md`, row L1 and the section "L1: Dispatch". Code read, as staged: `parts/dispatch_templates.py`, `wslib/dispatch.py`, and `AccessContractTests` in `tests/test_core.py`, the test that reads this table.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | The exceptions, the table; the dated amendments after it | Not blocking. The record is accepted, and the decision record template says an accepted record changes only by a paragraph that starts `Amended YYYY-MM-DD, <who or which slice>:`. Every earlier row this table gained came with one, such as "Amended 2026-11-21, M3 slice C4: the table gained `push_lease`", and M3 slice Z added an amendment only to date three changes made in place without one. The `dispatch_templates` row is added with no amendment, so a reader of the amendments cannot tell when or by which slice the part gained `wslib.dispatch`. Verified: the staged diff adds the row alone; the newest amendment is dated 2026-11-25; the template's "Accepted" bullet. The `decisions` check does not judge this, as the template says. | fixed: a paragraph "Amended 2026-11-28, M4 slice L1" now dates the row. |
| 2 | enforcement | The exceptions, the `dispatch_templates` row | Not blocking. The row says the part "calls only that parser, on text the snapshot holds." The test that holds parts to this table reads a part's import statements and allows, for this part, anything imported from `wslib.dispatch`. That module runs git and other processes, kills process groups and writes files and the edit ledger, unlike `wslib.shell` and `wslib.gitrules`, which the table's other engine rows name and which are pure. So a later edit to the part could call `_git` or `run_session` and the test would still pass: the sentence is held by prose, while the **In short** line says "a test fails on any other". Verified: `AccessContractTests.reaches` on `from wslib.dispatch import _git, run_session` returns `{'wslib.dispatch'}`, which the row's exception set allows; `wslib/dispatch.py` imports `subprocess`, `signal`, `shutil` and `wslib.ledger`. Moving `Template` and its parser into a module with no other imports would let the row grant only that module (inferred). | fixed: the parser moved to `wslib/dispatch_template.py`, which imports only `re`; the row and the part now name that module, so the access test no longer allows the dispatch's process and file code. |

## Checked with no finding

- contradiction, beyond finding 1: the row is true of the part as staged. It imports `DispatchError` and `Template` from `wslib.dispatch`, `markdown` and `finding`, which the base list allows, and calls `Template` on text from `snapshot.read`; `ws.py dispatch` loads a template through the same class in `load_template`. The **In short** line still holds. Verified: the code; `python3 -m unittest tests.test_core.AccessContractTests` passed both tests.
- step: the row gives no step. Verified, read.
- trigger: the title, the **In short** line and the headings are unchanged. Verified.
- placement: an exception to the access rule belongs in this table, which the test reads. Verified, read.
- eval-case: a decision record asks no behavior of an agent beyond the access rule, which the test holds. Verified, read.
