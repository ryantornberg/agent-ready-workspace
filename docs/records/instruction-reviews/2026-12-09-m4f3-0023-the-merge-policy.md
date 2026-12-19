---
kind: record
last-reviewed: 2026-12-09
covers: docs/decisions/0023-the-merge-policy.md
reviewed-at: a2345fb, with the uncommitted change of the author of the follow-up to M4 slice L5
---

# Instruction review: docs/decisions/0023-the-merge-policy.md

This records the third instruction review of decision 0023 in the follow-up to M4 slice L5, for its author and whoever settles its findings.

**In short:** 1 finding, not blocking: 1 enforcement.

## Scope

In scope: the diff against a2345fb to this page, in `.dispatch/change.diff`. It rewrites the amendment of 2026-12-09 in the "What it gave up" bullet "Some spellings get past the hook". Now the hook takes `ws.py` as "each word a Python or a shell is given that names it", and refuses "the launcher given another repository's `ws.py`, which the hook now reads too". It also names `wslib/start.py` given another folder, a computed path and a `ws.py` xargs supplies as what still gets past. The rest of "What it gave up" and the "Decision" bullet "The hook reads one repository" were read for agreement.

Read beside it: `AGENTS.md`, `INDEX.md`, the README's limits and decision 0004 as the author left them, `docs/layout.md` and `docs/templates/decision-record.md` on amending an accepted record. Code read: `wslib/wscalls.py`, `wslib/secretrules.py` (`program_name`) and `parts/review_gate.py` (`_here`, `_command`, `_merges`, `_merge`). Cases searched in `parts/review_gate.cases.json` for `launch.sh`. The reviewer read files with its read and search tools only, and ran no command, test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | enforcement | "What it gave up", the bullet "Some spellings get past the hook", its amendment of 2026-12-09 | Not blocking. The amendment says the launcher given another repository's `ws.py` is refused, "which the hook now reads too". That is true only when a Python or a shell runs the launcher, as in `bash wslib/launch.sh /tmp/evil/ws.py merge 5`, the one case that holds it. When the launcher is the program, as in `wslib/launch.sh /elsewhere/ws.py merge 5`, `wscalls._gate` returns `"program"`, and `starters` returns only index 0. `_here` then places only the launcher, which is at this repository's top, so in an `agent` repository the merge in the other repository passes the hook. The amendment's list of what still gets past names `start.py`'s spelling, a computed path and an xargs-supplied `ws.py`, but not this one. The stated refusal is wider than the code gives. Narrow it to a launcher run by a Python or a shell and add the program spelling to the list, or extend the broad reading and add a case. Verified, read: `_gate`, `starters`, `ws_arguments`, `_here` and `_merge`, and the case list. Inferred: the hook's answer, since nothing was run. | declined: verified, run: the shell parser gives a launcher run as the program by its name alone, `launch.sh`, so `_here` cannot place it at this repository's top and the merge rule refuses it under either policy, with "launch.sh is not the ws.py of a working copy of this repository". `wslib/launch.sh /tmp/evil/ws.py merge 5`, and the same line with `./` or a full path, are refused where the policy is `agent`; a `review_gate` case named for the instruction review of round 2 now holds it. So the page's sentence is true of both spellings |

## Checked with no finding

- contradiction: the amendment agrees with the README's limits that `start.py` given another folder, a computed path and an xargs-supplied `ws.py` get past the hook. It agrees with decision 0004's amendment of 2026-12-09 that the refusal reads each word a Python or a shell is given, and that only the exemption reads options. The "Decision" bullet "The hook reads one repository" still judges a computed command word as `merge`. Verified, read.
- step: a decision record adds no step. Verified, read.
- trigger: the **In short** line covers who publishes and merges, not how the hook reads a line, and the change does not touch it. Verified, read.
- placement: the change edits the same dated amendment of 2026-12-09, written by the same follow-up, inside the bullet it amends, as the decision record template allows. The earlier amendment of 2026-12-07 is left as it was. Verified, read.
- eval-case: a decision record asks no behavior of an agent on its own, and carries no proof mark. Verified, read.
