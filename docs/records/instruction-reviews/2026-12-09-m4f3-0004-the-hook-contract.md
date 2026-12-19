---
kind: record
last-reviewed: 2026-12-09
covers: docs/decisions/0004-the-hook-contract.md
reviewed-at: a2345fb, with the uncommitted change of the author of the follow-up to M4 slice L5
---

# Instruction review: docs/decisions/0004-the-hook-contract.md

This records the third instruction review of decision 0004 in the follow-up to M4 slice L5, for its author and whoever settles its findings.

**In short:** no findings.

## Scope

In scope: the diff against a2345fb to this page, in `.dispatch/change.diff`. It changes three places:

- The table row for `review_gate` now says that "its merge rule and `person_only` read every word that may start `ws.py`, since they refuse".
- The row for `person_only` adds that `wslib.wscalls` is "read at every word that may start it since 2026-12-09".
- The amendment of 2026-12-09 now says each runner has its own options that take a value, so Python's `-O` takes none and a shell's takes one. It also drops "such as Python 2's `-Q`" from the narrow reading's way round.

The amendment of 2026-12-05 and the rest of the table were read for agreement.

Read beside it: `AGENTS.md`, `INDEX.md`, decision 0023 and the README's limits as the author left them, `docs/layout.md` and `docs/templates/decision-record.md` on amending an accepted record. Code read: `wslib/wscalls.py` (`VALUES`, `STOPS`, `starters`, `starter`, `readings`, `read`), `parts/review_gate.py` (`_own_command`, `_merges`) and `parts/person_only.py` (`decide`). The reviewer read files with its read and search tools only, and ran no command, test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: `VALUES` is `{"python": ("-X", "-W", "-Q"), "shell": ("-o", "-O")}`, so Python's `-O` takes no value and a shell's takes one, as the amendment says. `-Q` is now in the walk, so dropping it as the example of an option the walk does not know is right. `starter` passes over only a single-letter flag, one of the runner's `VALUES` with its value, or `py`'s version, as "a single-letter option that takes a value and that the walk does not know" implies. `_merges` and `person_only.decide` both loop over `wscalls.readings`, and `_own_command` calls `wscalls.read`, as both rows say. The rows agree with decision 0023's amendment of 2026-12-09 and with the README's limits. Verified, read.
- step: a decision record adds no step. Verified, read.
- trigger: the change alters no **In short** line, purpose line or index row. Verified, read.
- enforcement: the rows name imports and readings that the code holds, and claim no refusal beyond what `readings` gives a Python or a shell. Verified, read.
- placement: both row changes carry "(amended 2026-12-09)" or "since 2026-12-09, as the amendment of that date says", and the paragraph change edits that same day's amendment. That is the form the decision record template allows. Verified, read.
- eval-case: a decision record asks no behavior of an agent on its own, and carries no proof mark. Verified, read.
