---
kind: record
last-reviewed: 2026-12-09
covers: docs/decisions/0004-the-hook-contract.md
reviewed-at: fdd4873, with the uncommitted change of the author of the follow-up to M4 slice L5
---

# Instruction review: docs/decisions/0004-the-hook-contract.md

This records the instruction review of decision 0004 as the follow-up to M4 slice L5 amends it, for its author and whoever settles its findings.

**In short:** 1 finding, not blocking: 1 enforcement.

## Scope

In scope: the diff against fdd4873 to this page, in `.dispatch/change.diff`. It makes two changes:

- The table's `review_gate` row says `wslib.wscalls` finds the review's own commands read narrowly, since that exempts, while `person_only` reads every word that may start `ws.py`, since it refuses. The edit is marked "(amended 2026-12-09)".
- A dated "Amended 2026-12-09, the follow-up to M4 slice L5" paragraph gives the two readings. It also says "A wrong answer in the narrow reading refuses a line it might have passed, never the reverse", and that the words xargs supplies count as computed.

The `person_only` row, the L6 amendment and the **In short** line were read for agreement.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/layout.md` (on amending a frozen record), `docs/templates/decision-record.md` ("How a record changes"), `docs/decisions/0023-the-merge-policy.md` and the README's limits. Code read: `wslib/wscalls.py` (`starters`, `starter`, `RUNNER_VALUES`, `readings`, `read`), `parts/review_gate.py` (`_own_command`, `_merges`) and `parts/person_only.py` (`decide`, `_computed_command`). The reviewer read files with its read and search tools only, and ran no command, test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | enforcement | The amendment of 2026-12-09, the sentence "A wrong answer in the narrow reading refuses a line it might have passed, never the reverse" | Not blocking. `starter` in `wslib/wscalls.py` treats a word as an option that takes the next word only when it is exactly `-X`, `-W`, `-o` or `-O`. Any other word that starts with `-` is passed over alone. So a combined short option, such as `python3 -OX ws.py review mark`, makes the narrow reading take `ws.py` as the script. Python reads `-X` there with `ws.py` as its value and runs a file named `review`. A long option that takes a value, such as `bash --rcfile ws.py review mark`, reads the same way. Each time, `_own_command` exempts a line that does not run `ws.py`, which is the reverse the sentence rules out. Running such a file needs a script the agent wrote, which the README already names as a way round every guard, so nothing new gets past. Still, the sentence states as fact a guarantee the code does not give. Say "nearly always refuses ..., and the exceptions run a script the agent wrote, a limit the README names", or drop "never the reverse". Verified, read: `starter`, `RUNNER_VALUES` and `_own_command`. Inferred: how Python and bash parse those options, since nothing was run. | fixed: `starter` in `wslib/wscalls.py` now gives no narrow reading after an option the walk cannot place, such as `-OX` or `--rcfile`; only a single-letter flag, or `-X`, `-W`, `-o` or `-O` with its value, is passed over. Two `review_gate` cases named for the instruction review of round 1 hold it, so the sentence is true |

## Checked with no finding

- contradiction: the amendment matches the code otherwise. `person_only.decide` and `review_gate._merges` loop over `wscalls.readings`, the broad reading, and refuse when any reading does. `_own_command` calls `wscalls.read`, the narrow reading. `_words` appends one computed word for what xargs supplies. The `review_gate` row and the closing paragraph agree with decision 0023's amended bullet in "What it gave up". Verified, read.
- step: a decision record adds no step. Verified, read.
- trigger: the **In short** line names neither `wscalls` nor `person_only`'s reading, so the amendment changes nothing it sums up, and the decision record template does not ask for an edit to it. Verified, read.
- placement: the change is a dated "Amended" paragraph, as layout and the decision record template ask of a frozen record. The table row's in-place edit carries "(amended 2026-12-09)", as earlier rows in this table carry theirs. It does not name who, as the template's form for an amendment inside an item asks, but the dated paragraph below does. Verified, read.
- eval-case: a decision record asks no behavior of an agent on its own, and carries no proof mark. Verified, read.
