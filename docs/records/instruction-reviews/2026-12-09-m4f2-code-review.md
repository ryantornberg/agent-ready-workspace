---
kind: record
last-reviewed: 2026-12-09
covers: docs/code-review.md
reviewed-at: fdd4873, with the uncommitted change of the author of the follow-up to M4 slice L5
---

# Instruction review: docs/code-review.md

This records the instruction review of code review in the follow-up to M4 slice L5, for its author and whoever settles its findings.

**In short:** no findings.

## Scope

In scope: the diff against fdd4873 to this page, in `.dispatch/change.diff`. It changes three things:

- The review date moves to 2026-12-09.
- "On your own branch", step 3: a deferred security or architecture finding, or a deferred blocker, also shows the basis a decline needs, and the quoted register row is not that basis.
- Step 5: a blocker from an earlier round may be deferred, and needs that basis whether declined or deferred. The mark also refuses a deferred one with no basis, and does not show who wrote an acceptance.

The rest of "On your own branch" and the rules table were read for agreement.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/review-orchestrator.md` ("The mark", "The finding lifecycle"), `docs/templates/defect-register.md` and the README's checks table. Code read: `wslib/mark.py` (`_basis_missing`, `declined_without_basis`, `deferred_without_basis`, `declined_without_home`, `refusals`, and the patterns `ACCEPTED`, `TRACKER_KEY`, `QUOTE` and `COMMENT`). The reviewer read files with its read and search tools only, and ran no command, test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: steps 3 and 5 agree with the code. `refusals` stops on a blocker the marked round reported unless it is declined with a basis, and `deferred_without_basis` asks the same basis of an earlier round's deferred blocker. `defects.unquoted` removes the quoted register row before `_basis_missing` reads the disposition, so the quote is not the basis, as step 3 says. Step 3's "a deferred blocker" does not say that a deferral is enough. Step 5 then says a blocker of the marked round cannot be deferred, so the two hold together. Step 3 also says only a security or architecture finding's ticket is where the defect lives, which matches `declined_without_home`. Verified, read.
- step: the page is for a person. The agent writes each disposition in the form the finding lifecycle gives, such as `accepted by AB 2026-11-30`, which `ACCEPTED` reads. So "your initials and the date" needs no format here. Verified, read.
- trigger: the purpose line and the **In short** line are unchanged. Verified, read in the diff.
- enforcement: the new "needs" is stated with its enforcement: step 5 says `python3 ws.py review mark` refuses a declined or deferred blocker, or security or architecture finding, with no ticket or signed-off acceptance. Verified, read: the step and `refusals`. Inferred: that the tests hold it, since the reviewer ran none.
- placement: the page states the rule in plain words for a person and links the finding lifecycle and the mark for the forms, as a reference page that pairs with the playbook should. The review date moved with the edit. Verified, read.
- eval-case: the page is a reference for a person, and asks no new behavior of an agent beyond the playbook it links. Verified, read.
