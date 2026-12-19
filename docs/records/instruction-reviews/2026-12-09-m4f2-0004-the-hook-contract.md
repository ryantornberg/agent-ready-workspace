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

## Re-check

A fresh session's reading after the fix round. It read the page, the diff against fdd4873 in `.dispatch/change.diff`, `wslib/wscalls.py` as it stands (`starter`, `RUNNER_VALUES`, the module's docstring) and the three new cases in `parts/review_gate.cases.json`. It read files with its read and search tools only, and ran no command, test or check.

| # | Verdict | Evidence |
|---|---|---|
| 1 | Confirmed fixed. The page is unchanged; the code now makes its sentence hold for the spellings the finding named. | `starter` now returns None for any word that starts with `-` and is neither `-c`, `-m`, one of `RUNNER_VALUES` nor a single letter, so `-OX` and `--rcfile` give no narrow reading and `_own_command` exempts nothing. The cases "ws.py after a combined short option, naming a record, ..." and "ws.py after a long option that may take it as its value, ..." expect a refusal, and "the review's own command after python3 -u still passes" expects a pass. Verified, read: `starter` and the three cases. Inferred: that the cases pass, since none was run. A search of the pages and parts for a `python3` with a long or combined option before `ws.py` found only the new case, so no page tells an agent to write a spelling the fix now refuses. Verified, searched. |

**What a fix broke:** nothing found. The change narrows only the exempting reading, so it can only refuse more lines. The broad reading, `starters` and `readings`, is unchanged. Not blocking. Verified, read.

**What the first reading missed:**

- Not blocking. The sentence "never the reverse" still has exceptions the fix does not reach: a single-letter option that takes the next word as its value, other than `-c`, `-m` and those in `RUNNER_VALUES`, is passed over as a flag. Python 2's `-Q`, as in `python2 -Q ws.py review mark`, and ksh93's `-R`, as in `ksh -R ws.py review mark`, would take `ws.py` as the option's value and run a file named `review`, while the narrow reading takes `ws.py` as the script; `RUNNERS` matches both `python2` and `ksh`. As with the first finding, running such a file needs a script the agent wrote, a limit the README already names, so nothing new gets past. Add those options to `RUNNER_VALUES`, or soften "never the reverse". Verified, read: `starter`, `RUNNERS` and `RUNNER_VALUES`. Inferred: how Python 2 and ksh93 parse those options, since nothing was run.

Author's dispositions after the re-check, 2026-12-09: fixed, the amendment and the `wslib/wscalls.py` docstring no longer say "never the reverse"; each names the single-letter option the walk does not know, such as Python 2's `-Q`, and the agent's own file it needs, which the README names as a way round every guard. No further re-check.
