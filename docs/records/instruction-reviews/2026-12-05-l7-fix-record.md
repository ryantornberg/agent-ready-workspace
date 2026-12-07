---
kind: record
last-reviewed: 2026-12-05
covers: docs/templates/fix-record.md
reviewed-at: 3387c05, with the uncommitted change of the M4 slice L7 author
---

# Instruction review: docs/templates/fix-record.md

This records the instruction review of M4 slice L7's change to the fix record template, for its author and whoever works down it.

**In short:** 1 finding, none blocking: 1 placement.

## Scope

In scope: the uncommitted diff against cec5308 to this page, which rewrites the bullet "Committing it" under "Filling it in". It now links procedure endings' "A record about a branch", says the second commit keeps a review mark standing, and says where a review round's record goes. The rest of the page was read for lines the change makes stale: "When to write one", "Where copies live", the other bullets of "Filling it in" and "Rules".

Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/fix-a-bug.md` (steps 5 and 6), `docs/procedure-endings.md` as the author left it, `docs/playbooks/review-orchestrator.md` (step 10, "Collecting", "The mark"), `docs/records/README.md`.

This session had no shell, so nothing was run. Each verified mark rests on reading the files named.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | placement | "Filling it in", the bullet "Committing it" | Not blocking. The bullet links procedure endings' "A record about a branch", then restates that section's second bullet in its own words: "That second commit changes only the record, so a review mark on the fix's commit still stands, and the tip needs no review of its own." Procedure endings states that rule, as "It keeps the branch's review", and the instruction review counts a rule restated instead of linked as a placement finding. The restatement also narrows the rule: the mark stands on the reviewed commit, which after a fix round is later than "the fix's commit". Drop the sentence, or point to that bullet. Verified, read: procedure endings' "A record about a branch"; review orchestrator's "The mark", order step 3. | fixed: the sentence is replaced by a link to procedure endings' bullet, "keeps the branch's review". |

## Checked with no finding

- contradiction: the bullet agrees with procedure endings: a fix record is one of the records the section names, and it is pushed with the fix's branch, the exception the push table and "Off main" carry. The order agrees with the review orchestrator: the pull request opens only after the mark, so the commit "after the push" that fills in the pull request is a record-only commit after the mark. The review round's record goes where step 10 says: on your own branch, the findings record `python3 ws.py review collect` writes. Verified, read.
- step: each instruction names its place and time, and the links resolve: `../procedure-endings.md#a-record-about-a-branch`, `#the-order`, `#the-commit`. Verified, read.
- trigger: the purpose and **In short** lines are unchanged, and INDEX.md's row "A fix record; where a fix's report goes" still routes here. Verified, read.
- enforcement: the rules row "The record is committed with the fix on the fix's branch, and again after the push with the report filled" keeps its `prose` tag, which is true; no part holds where a fix record is committed. Verified, read.
- eval-case: the page is a template with no proof mark, and the behavior it asks, committing the record on the fix's branch twice, was asked before cec5308, as the diff's removed line shows. The new sentences explain, and ask nothing new. Verified, read.
