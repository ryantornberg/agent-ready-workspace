---
kind: record
last-reviewed: 2026-12-07
covers: README.md
reviewed-at: 2a661bd
---

# Instruction review: README.md

This records the instruction review of the README as m4/l4 joins main at 3ba004b, for the branch's author.

**In short:** 1 finding, none blocking: 1 enforcement.

## Scope

In scope: the diff against 3ba004b to this page, in `.dispatch/change.diff`, read against the text main holds. The diff changes two rows of "What is checked, and by what". The `review collect` row says the collector prints the round's findings, blocking first, with at most five nits and a count of the rest. The review mark row adds what the mark asks of a fixed, a declined and a deferred row, and names `python3 ws.py defects check`. The other review rows, the `person_only` row, and the "Limits" bullets on the collector, the mark, the base's engine, a change of base, the mark's format, `review_gate` and `person_only` were read for lines that disagree with the change. Finding 1 is on such a bullet, which the diff does not touch.

Read in the working folder: `wslib/mark.py`, `tests/test_finding_lifecycle.py`, `not_a_person` in `wslib/review.py`, the gate and `grade.py` steps of `.github/workflows/ci.yml` by search, and, from the diff, `wslib/defects.py`, `wslib/collect.py` (`shown`, `report`, `carried`), `wslib/review.py` (`command`) and `wslib/runner.py` (`command_defects`). Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/parts.md`, `docs/playbooks/review-orchestrator.md`, `docs/records/defects.md`, and the README's earlier records `2026-12-05-l4r1-readme.md`, `2026-12-07-l4r2-readme.md`, `2026-12-07-l3ci-join2-readme.md` and `2026-12-07-l3ci3-readme.md`.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command or a test would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | enforcement | "Limits", the bullet "`person_only` and the commands themselves stop an agent's mistake" | Not blocking. The bullet says the hook reads `ledger --close`, `review cap`, `review accept` and `teach-back`, then that "`ledger --close` and `review cap` also refuse when `CLAUDECODE` or `WS_DISPATCH` is set, or standard input is not a terminal". It leaves out `review accept`, which refuses itself the same way: `accept` in `wslib/mark.py` calls `not_a_person`, and this branch moves the check there and adds `AcceptTests` for it. The `person_only` row of "What is checked, and by what" names all three. A reader of the bullet alone takes `review accept` as held by the hook only. The line is older than this branch. Two earlier records, `2026-12-05-l4r1-readme.md` and `2026-12-07-l4r2-readme.md`, noted it outside their findings, and no row of the defect register names it, so nothing holds it. Add `review accept` to that sentence. Verified, read: the bullet, the row, `accept`, `not_a_person`, `AcceptTests`, both records and the register. Inferred: how a reader takes it. | fixed: the sentence names `review accept` beside the other two |

## Checked with no finding

- contradiction: the mark row's new conditions match `fixed_without_check`, `declined_without_home` and `deferred_problem`, which `refusals` calls for every row. They are conditions for writing a mark. Main's bullets on CI's mark step and the base's engine are about reading one: `gate` and `verify` read the mark, its two records' hashes and the fingerprint, and judge no disposition. So main's "its mark step checks the mark and its records, not the review" still holds. The branch does not change the mark's version, its fields or its fingerprint, so the bullet on a change of the mark's format does not reach it. Verified, read.
- step: the two rows ask no action of an agent. `python3 ws.py defects check` has its parser and its command in `wslib/runner.py`. The headings and the decision record the rows link exist. Verified, read.
- trigger: the page's opening and its "What is here" table are not changed by the diff, and the `INDEX.md` row that routes to the checks table, on environment variables, is not touched by it. Verified, read.
- placement: each row sums up its rule, and the mark row links "The mark" for the conditions. The README is not in the always-loaded layer. Verified, read.
- eval-case: the rows describe commands and ask no new behavior of an agent. The behavior sits on the review orchestrator, which is unproven with `prove-by: M6`. Verified, read.
