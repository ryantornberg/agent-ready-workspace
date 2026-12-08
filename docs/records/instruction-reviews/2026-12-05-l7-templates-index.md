---
kind: record
last-reviewed: 2026-12-05
covers: docs/templates/README.md
reviewed-at: 3387c05, with the uncommitted change of the M4 slice L7 author
---

# Instruction review: docs/templates/README.md

This records the instruction review of M4 slice L7's change to the templates index, for its author and whoever works down it.

**In short:** 2 findings, none blocking: 1 contradiction, 1 trigger.

## Scope

In scope: the uncommitted diff against cec5308 to this page, which changes two rows of "Record shapes another page defines": the red team review record's "Use it when" cell gains a milestone before its sign-off, and the handoff note's "Your copy goes" cell names keep mode's folder. The rest of the page was read for lines the change makes stale: the other rows of that table and the closing line.

Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/red-team-review.md` and `docs/playbooks/handoff.md` as the author left them, `docs/records/README.md`.

This session had no shell, so nothing was run. Each verified mark rests on reading the files named.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | trigger | "Record shapes another page defines", the row "Red team review record" | Not blocking. The changed "Use it when" cell reads "A fresh session attacks a finished plan or spec, or a milestone before its sign-off." Red team review's "When it runs" says a spec "is reviewed with the plan that holds it, never alone", and the page fits a hand-off plan or a requirements document, which the row leaves out. So the row fires on a spec alone, which the playbook refuses, and stays quiet on a requirements document, which it takes. Word it as the playbook's purpose line does: a finished plan, a requirements document, or a milestone before sign-off. Verified, read: red team review's purpose line and "When it runs". | fixed: the cell now reads "a finished hand-off plan, a requirements document, or a milestone before its sign-off", as the playbook's purpose line does. |
| 2 | contradiction | The closing line, "Every records folder is listed in records" | Not blocking. The changed handoff row sends a kept note to `docs/records/handoffs/`, a new records folder, and `docs/records/README.md` has no row for it. So the closing line, true of the folders it named before, is false once the change lands. The same index also has no row for `reviews/marks/`, where the review mark goes, which predates this change. Add the rows there, or soften the line. Verified, read: the table in `docs/records/README.md`. | fixed: `docs/records/README.md` has a row for `handoffs/` in the same commit; it is a record page, so the reviewer's folder did not hold the uncommitted change. A row for `reviews/marks/` is added too. |

## Checked with no finding

- step: the rows ask no action beyond opening the linked page, and every link the changed rows hold resolves: `../playbooks/red-team-review.md#the-record`, `../playbooks/handoff.md#the-note` and `#two-modes`. The keep-mode path matches handoff's step 3. Verified, read.
- enforcement: the page has no rules table, and the changed rows add no must or never. Verified, read.
- placement: the rows point to the pages that hold the shapes and restate none of their rules. Verified, read.
- eval-case: the page is a reference index with no proof mark, and the rows ask no new behavior of an agent. Verified, read.
