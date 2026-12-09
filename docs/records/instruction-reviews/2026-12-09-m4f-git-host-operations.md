---
kind: record
last-reviewed: 2026-12-09
covers: docs/playbooks/git-host-operations.md
reviewed-at: 7436f6e, with the uncommitted change of the author of the follow-up to M4 slice L5
---

# Instruction review: docs/playbooks/git-host-operations.md

This records the instruction review of git-host operations as the follow-up to M4 slice L5 changes it, for its author and whoever settles its findings.

**In short:** no findings.

## Scope

In scope: the diff against 0724164 to this page, in `.dispatch/change.diff`. It changes the paragraph on publishing and merging in this repository, under "Which writes need a yes", and the row "Publish and merge" of the operations table. Both now say that a person publishes a pull request that changes the engine, `ws.py` or `wslib/`, and that an agent may merge one only from a working copy on main. A change to `.github/workflows/` stays a person's to publish and merge. The rest of "Which writes need a yes" and the row "Retarget" were read for agreement.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/changing-the-machinery.md` (step 6), decision 0023, the review orchestrator's "The gate" and the README's limits. The reviewer had no shell and ran no command, test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the paragraph and the row agree with each other, with changing the machinery's step 6, with decision 0023's amendment and with "The gate". The paragraph labels both cases as exceptions to the contract's rule that agents publish and merge here. Changing the machinery no longer points back to this page for the engine rule, so the two pages do not each defer to the other. Verified, read.
- step: the row names the commands, and links changing the machinery for the working copy the merge needs. The open question of what counts as a working copy on main is recorded once, on that page's record, since that page owns the rule. Verified, read.
- trigger: the purpose line, the **In short** line and the headings are unchanged. Verified, read.
- enforcement: the row says the commands refuse a change to `.github/workflows/`. For the engine rule it says what a person and an agent do, and changing the machinery says no command refuses it. Verified, read.
- placement: both places state the rule in a clause and link the page that owns it. Verified, read.
- eval-case: the page is marked `proof: unproven`, `prove-by: M8`. Verified, read.
