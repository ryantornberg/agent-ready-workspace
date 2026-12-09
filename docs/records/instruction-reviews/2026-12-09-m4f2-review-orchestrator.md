---
kind: record
last-reviewed: 2026-12-09
covers: docs/playbooks/review-orchestrator.md
reviewed-at: fdd4873, with the uncommitted change of the author of the follow-up to M4 slice L5
---

# Instruction review: docs/playbooks/review-orchestrator.md

This records the second instruction review of the review orchestrator in the follow-up to M4 slice L5, for the author who settles its findings.

**In short:** 2 findings, 1 blocking: 1 contradiction, 1 step.

## Scope

In scope: the diff against fdd4873 to this page, in `.dispatch/change.diff`. It changes three places:

- "What exists today and what is planned": the row on checking deferred findings says `review mark` also refuses a deferral that lacks the basis the mark asks of some.
- "The mark", the deferred-row bullet: the register row's quoted Where cell is neither the ticket's quote nor a person's acceptance.
- "The mark", the declined-row bullet: it now covers each declined blocker from an earlier round as well as each declined security or architecture finding.

The rest of "The mark", "The finding lifecycle", the paragraph after the steps and the **In short** line were read for agreement.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/code-review.md`, `docs/templates/defect-register.md`, the README's checks table and `docs/changing-the-machinery.md`. Code read: `wslib/mark.py` (`_ticket_shown`, `_basis_missing`, `declined_without_basis`, `deferred_without_basis`, `declined_without_home`, `refusals`) and `wslib/defects.py` (`check`). The reviewer read files with its read and search tools only, and ran no command, test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "The mark", the bullet on each declined security or architecture finding, against the bullet "Every declined row names where the defect now lives" | Blocking. The changed bullet now opens "Each declined security or architecture finding, and each declined blocker from an earlier round, names a tracker key with a quote ... or an acceptance ...". It goes on: "The ticket is then where the defect lives; an acceptance also names a path or a register row". Read as written, a declined blocker of the code dimension needs no path when it names a ticket with a quote. The bullet above it says "A tracker key is such a place only for a security or architecture finding". The code agrees with that bullet: `declined_without_home` takes a shown ticket as the defect's home only when the row's dimension is in `BASIS_DIMENSIONS`. An author who follows the changed bullet writes `declined: ABC-12 says "the cache is rebuilt nightly"` for an earlier code blocker, and `python3 ws.py review mark` refuses it. Say "For a security or architecture finding, the ticket is then where the defect lives; an acceptance, or a ticket for a blocker of another dimension, also names a path or a register row." Verified, read: both bullets and `declined_without_home`. Inferred: the refusal, since no command was run. | fixed: the bullet now says the ticket is the home only of a security or architecture finding, and an acceptance, and any other declined blocker, also names a path or a register row |
| 2 | step | "The finding lifecycle", the row "A decline names where the defect now lives" | Not blocking. The **In short** line and the paragraph after the steps send the author to the lifecycle to settle each finding between rounds. The lifecycle opens: "These rules hold from the first round to the mark." Its decline row asks a basis only of "A declined security or architecture finding, whatever its severity". It does not ask one of a declined blocker of another dimension, from an earlier round or the marked one. The changed bullet in "The mark" and `refusals` both ask it: `declined_without_basis` runs with `earlier_blocker`, and with `every_dimension=True` for the marked round's blockers. The deferral row beside it already names the deferred blocker from an earlier round, so only the decline row is behind. "The mark" on the same page states the rule, and `review mark` names the reason when it refuses, so an agent that reads the whole page reaches it. Add "and a declined blocker of any dimension, from any round" to the row's basis sentence. Verified, read: the row, "The mark" and `refusals`. | fixed: the lifecycle's decline row now asks the basis of a declined blocker of any dimension, from any round, and says such a blocker still names a path or a register row |

## Checked with no finding

- trigger: the purpose line is unchanged. The **In short** line still names the basis for the marked round's blockers alone. It is a summary that sends the author to the lifecycle, which is why finding 2 is filed against the lifecycle row. Verified, read.
- enforcement: the changed table row says `review mark` refuses a deferral with no basis, and `defects check` does not. That matches `check` in `wslib/defects.py`, which reports only missing or closed rows, and `deferred_without_basis`, which only `refusals` calls. The deferred-row bullet's "neither the ticket's quote nor a person's acceptance" matches `deferred_without_basis`, which strips the quoted Where cell through `defects.unquoted` before `_basis_missing` reads the disposition. Verified, read.
- placement: the three changes sit in the table row and the bullets that already owned their topics, and link "The mark" and "The finding lifecycle" rather than restating them. Verified, read.
- eval-case: the page is marked `proof: unproven`, `prove-by: M6`. Its review date, 2026-11-30, is within the 180 days `stale_pages` allows. Verified, read.

## Re-check

A fresh session's reading after the fix round. It read the page as the author left it ("The mark", "The finding lifecycle", the **In short** line), the diff against fdd4873 in `.dispatch/change.diff`, and `wslib/mark.py` (`BASIS_DIMENSIONS`, `_basis_missing`, `declined_without_basis`, `deferred_without_basis`, `declined_without_home`, and the part of `refusals` that calls them). It read files with its read and search tools only, and ran no command, test or check.

| # | Verdict | Evidence |
|---|---|---|
| 1 | Confirmed fixed. | The bullet in "The mark" now says "For a security or architecture finding the ticket is then where the defect lives; an acceptance, and any other declined blocker, also names a path or a register row". That matches `declined_without_home`, which takes a shown ticket as a home only when the row's dimension is in `BASIS_DIMENSIONS`, and the bullet above it, "A tracker key is such a place only for a security or architecture finding". Verified, read. |
| 2 | Confirmed fixed. | The lifecycle's decline row now says "A declined security or architecture finding, whatever its severity, and a declined blocker of any dimension, from any round, also needs that ticket or an acceptance ...; a blocker of another dimension still names a path or a register row." That matches `refusals`: the marked round's blockers go through `declined_without_basis(row, every_dimension=True)`, and every other row through `declined_without_basis(row, earlier_blocker)`. Verified, read. |

**What a fix broke:** nothing found. The two fixed passages now say the same thing, and both agree with the deferral row beside the decline row and with the deferred-row bullet in "The mark". Not blocking. Verified, read.

**What the first reading missed:** nothing found. Not blocking. Verified, read.
