---
kind: record
last-reviewed: 2026-12-09
covers: docs/decisions/0023-the-merge-policy.md
reviewed-at: fdd4873, with the uncommitted change of the author of the follow-up to M4 slice L5
---

# Instruction review: docs/decisions/0023-the-merge-policy.md

This records the second instruction review of decision 0023 in the follow-up to M4 slice L5, for its author and whoever settles its findings.

**In short:** 1 finding, not blocking: 1 placement.

## Scope

In scope: the diff against fdd4873 to this page, in `.dispatch/change.diff`. It adds a phrase to the "Decision" bullet "The hook reads one repository": "or the words `xargs` supplies", so a command word from those, too, is judged as `merge`. The rest of "Decision", the "What it gave up" bullet on spellings that get past the hook, and the **In short** line were read for agreement.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/layout.md` (on amending a frozen record), `docs/templates/decision-record.md` ("How a record changes"), `docs/decisions/0004-the-hook-contract.md` and the README's limits. Code read: `wslib/wscalls.py` (`_words`, `readings`) and `parts/review_gate.py` (`_merges`). Cases read in `parts/review_gate.cases.json`: "a merge word xargs supplies to ws.py in a person repository is refused" and "xargs giving ws.py review status its branch in a person repository passes". The reviewer read files with its read and search tools only, and ran no command, test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | placement | "Decision", the bullet "The hook reads one repository" | Not blocking. The record is `status: accepted`, so it is frozen. Layout says such a record "changes only by a dated 'Amended' paragraph". The decision record template allows an amendment inside an item when it carries `amended YYYY-MM-DD by <who>`. The change adds "or the words `xargs` supplies" to this bullet in place, with no date and no author. The fact is already dated in "What it gave up", whose amendment of 2026-12-09 says the words xargs supplies count as computed. So a reader of this bullet cannot tell that the clause came after acceptance. Mark the clause "(amended 2026-12-09 by the follow-up to M4 slice L5)", as decision 0004's row does, or leave the bullet as it was and rely on the dated paragraph. Verified, read: the diff, layout's paragraph and the template's "How a record changes". | fixed: the clause now reads "(amended 2026-12-09 by the follow-up to M4 slice L5)" |

## Checked with no finding

- contradiction: the new clause matches the code. `wscalls._words` adds one computed word for what xargs supplies. `_merges` judges each reading, and a computed command word as `merge`. The two cases above hold both directions: a computed command word is refused, and a literal `review status` with a computed branch passes. The clause also agrees with "What it gave up" and with decision 0004's amendment of 2026-12-09. Verified, read.
- step: a decision record adds no step. Verified, read.
- trigger: the **In short** line sums up who publishes and merges, not how the hook reads a line. The clause changes nothing it covers. Verified, read.
- enforcement: the clause names behavior that the case "a merge word xargs supplies to ws.py in a person repository is refused" holds. Verified, read. Inferred: that the case passes, since none was run.
- eval-case: a decision record asks no behavior of an agent on its own, and carries no proof mark. Verified, read.

## Re-check

A fresh session's reading after the fix round. It read the page as the author left it, the diff against fdd4873 in `.dispatch/change.diff`, and decision 0004's dated paragraph of 2026-12-09. It read files with its read and search tools only, and ran no command, test or check.

| # | Verdict | Evidence |
|---|---|---|
| 1 | Confirmed fixed. | The bullet "The hook reads one repository" now reads "as from a variable or the words `xargs` supplies (amended 2026-12-09 by the follow-up to M4 slice L5), is judged as `merge`". That carries the date and who, the form the decision record template asks of an amendment inside an item, and matches the "Amended 2026-12-08 by M4 slice L5's builder" marks elsewhere in "Decision". Verified, read. |

**What a fix broke:** nothing found. The parenthesis sits inside the sentence it dates, and the sentence still says a command word the hook cannot read is judged as `merge`. Not blocking. Verified, read.

**What the first reading missed:** nothing found. The amended bullet still agrees with "What it gave up", whose amendment of 2026-12-09 says the words xargs supplies count as computed, and with decision 0004's paragraph of the same date. Not blocking. Verified, read.
