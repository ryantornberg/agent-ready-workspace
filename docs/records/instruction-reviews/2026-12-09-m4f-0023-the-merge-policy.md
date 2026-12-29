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

## Re-check

A fresh session at the worker tier re-checked the page on 2026-12-09. It worked in a folder at d142b39 that holds the pages as the author left them, with the change, `git diff 0724164` with the pages, in `.dispatch/change.diff`. Read: the page's **In short** line and "Decision" and "What it gave up" sections; changing the machinery's step 6; the README's limits; `parts/review_gate.py` and `wslib/wscalls.py` in the diff; `AGENTS.md`. The session had no shell, so nothing was run.

| # | Verdict | Evidence |
|---|---|---|
| 1 | Settled. | The **In short** line now reads "In an `agent` repository, agents publish and merge once CI passes, except what changing the machinery leaves to a person: a change to `.github/workflows/`, and the publishing of a change to the engine, which an agent merges only from a working copy on main." That agrees with the amended `agent` bullet and with changing the machinery's step 6, so a reader of the summary alone no longer takes an engine change as an agent's to publish. Verified, read. |

What a fix broke:

- Nothing. The new **In short** wording names the same two exceptions as the `agent` bullet, in the same terms. The other thing changing the machinery leaves to a person, a pull request on a base from before slice L3 or L6, is a property of the base, which this page's own bullet "A pull request whose base is from before this slice is a person's to publish and merge" states; the summary need not carry it. Verified, read.

What the first reading missed:

- Nothing new in the scope. Verified, read.
