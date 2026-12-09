---
kind: record
last-reviewed: 2026-12-09
covers: docs/decisions/0023-the-merge-policy.md
reviewed-at: 7436f6e, with the uncommitted change of the author of the follow-up to M4 slice L5
---

# Instruction review: docs/decisions/0023-the-merge-policy.md

This records the instruction review of decision 0023 as the follow-up to M4 slice L5 amends it, for its author and whoever settles its findings.

**In short:** 1 finding, not blocking: 1 contradiction.

## Scope

In scope: the diff against 0724164 to this page, in `.dispatch/change.diff`, which adds two dated amendments. The first, on the `agent` bullet, names that policy's two exceptions: a pull request that changes `.github/workflows/`, and one that changes the engine (Q155). The second, on the "What it gave up" bullet about spellings that get past the hook, says the hook's reading of `ws.py` was redesigned under round rule 3. The whole page was read for agreement with both amendments.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/layout.md` ("The opening", on amending a frozen page), `docs/changing-the-machinery.md` (step 6), the README's limits, `docs/parts.md` (the `review_gate` row), `docs/records/defects.md`, and the plan's "Changes after approval" entries for Q155 and Q156. Code read in the diff: `wslib/wscalls.py`, `parts/review_gate.py` (`_ws`, `_own_command`) and the new cases in `parts/review_gate.cases.json`. The reviewer had no shell and ran no command, test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | The **In short** line, against "Decision", the `agent` bullet | Not blocking. The **In short** line still says "In an `agent` repository, agents publish and merge once CI passes", with no exception. The amended `agent` bullet now says a person publishes and merges a change to `.github/workflows/`, and publishes a change to the engine, which an agent merges only from a working copy on main. Layout's "The opening" says an amendment edits the **In short** line when it changes what that line sums up, so the line stays true for a reader who reads only it. An agent that reads only the summary would take an engine change as its own to publish. The procedure an agent follows to publish, changing the machinery's step 6, states the exception, so it is not blocking. Verified, read: the line, the bullet and layout's paragraph. | fixed: the In short line names the exceptions changing the machinery leaves to a person |

## Checked with no finding

- step: neither amendment adds a step. The engine exception names the pages as its only guard, and changing the machinery gives the steps. Verified, read.
- trigger: covered by finding 1, which is filed as a contradiction because the summary and the bullet disagree. The title and headings are unchanged. Verified, read.
- enforcement: the first amendment says no command refuses an engine change from elsewhere, so the pages are the only guard. That is a true statement that the rule has no enforcement. The second amendment's claims match the code. To refuse, `wscalls.read` reads broadly, and the hook's merge rule calls `_ws(call)` that way. To exempt, `_own_command` calls `_ws(call, strict=True)`. The cases `python3 -O ws.py merge in a person repository is refused` and `a merge word xargs supplies to ws.py in a person repository is refused` hold the two refusals. Verified, read.
- placement: both changes are dated "Amended" paragraphs on the bullets they change, as layout's rule for a frozen decision record asks. Q155's answer matches the plan's entry: an agent may merge an engine change only from a working copy on main. Verified, read.
- eval-case: a decision record asks no behavior of an agent on its own, and carries no proof mark. Verified, read.
