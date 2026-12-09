---
kind: record
last-reviewed: 2026-12-09
covers: docs/templates/defect-register.md
reviewed-at: fdd4873, with the uncommitted change of the author of the follow-up to M4 slice L5
---

# Instruction review: docs/templates/defect-register.md

This records the instruction review of the defect register template in the follow-up to M4 slice L5, for its author and whoever settles its findings.

**In short:** 1 finding, not blocking: 1 enforcement.

## Scope

In scope: the diff against fdd4873 to this page, in `.dispatch/change.diff`. It adds two sentences to the second bullet of "When to add a row". A deferred security or architecture finding, or a deferred blocker, also needs the basis a decline needs. The key a `filed` row holds is not that basis. The rest of the page was read for agreement, its "Filling it in" bullet on reconciling and its rules table among it.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/review-orchestrator.md` ("What exists today and what is planned", "The mark", "The finding lifecycle") and `docs/code-review.md`. Code read: `wslib/defects.py` (`check`), and `wslib/mark.py` (`_basis_missing`, `deferred_without_basis`, `refusals`). The reviewer read files with its read and search tools only, and ran no command, test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | enforcement | "When to add a row", the bullet on a finding the review orchestrator records | Not blocking. The new sentence says a deferred security or architecture finding, or a deferred blocker, "also needs the basis a decline needs". It links the mark but names no command that holds this. The next sentence names `python3 ws.py defects check`, which fails a deferral whose row is closed, missing or not committed. "Filling it in" names the same command as the template's check. `defects check` does not judge the basis: `check` in `wslib/defects.py` reports only deferrals with no open register row. Only `python3 ws.py review mark` refuses a deferral with no basis, through `deferred_without_basis`. So an author who runs the one command the page names sees a pass, and finds the gap only at the mark. Say that `review mark` refuses such a deferral and `defects check` does not. Verified, read: `check` and `refusals`. | fixed: the bullet now says `review mark` refuses a deferral without the basis, and `defects check` does not judge it |

## Checked with no finding

- contradiction: the new sentences agree with the mark and the lifecycle. `deferred_without_basis` takes the quoted Where cell out first, through `defects.unquoted`, before it looks for a basis. A `filed` row's key sits in its State cell, which a disposition does not quote. So the key counts only when the author writes it with a quote or comment id, which matches "The key a `filed` row holds is not that basis". "A deferred blocker" is a condition the deferral must meet, not one that is enough; the linked mark says a blocker of the marked round cannot be deferred. Verified, read.
- step: the bullet gives the forms to write and links the mark for the rest. No new input or decision is left without a default. Verified, read.
- trigger: the purpose line, the **In short** line and the headings are unchanged. Verified, read in the diff.
- placement: the rule's home is the review orchestrator. Here it is one sentence with a link, on the page an author reads when they defer to a row. The page's review date, 2026-11-22, is within the 180 days `stale_pages` allows in `workspace.json`. Verified, read.
- eval-case: the page is a template that asks no new behavior of an agent beyond what the playbook it links already asks. Verified, read.

## Re-check

A fresh session's reading after the fix round. It read the page as the author left it, the diff against fdd4873 in `.dispatch/change.diff`, and `wslib/mark.py` (`deferred_without_basis` and the part of `refusals` that calls it). It read files with its read and search tools only, and ran no command, test or check.

| # | Verdict | Evidence |
|---|---|---|
| 1 | Confirmed fixed. | The bullet now says "`python3 ws.py review mark` refuses a deferral without it; `python3 ws.py defects check` does not judge the basis." That matches the code: `deferred_without_basis` is called from `refusals` in `wslib/mark.py`, and `check` in `wslib/defects.py` reports only deferrals with no open register row, as the first reading found. Verified, read. |

**What a fix broke:** nothing found. The bullet now names `python3 ws.py defects check` in two sentences in a row, the first to say what it does not judge and the second to say what it fails. That reads as a repeat but says nothing false, and "Filling it in" still names `defects check` for the other direction of reconciling only, which stays true. Not blocking. Verified, read.

**What the first reading missed:** nothing found. Not blocking. Verified, read.
