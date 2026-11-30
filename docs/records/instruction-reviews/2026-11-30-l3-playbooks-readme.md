---
kind: record
last-reviewed: 2026-11-30
covers: docs/playbooks/README.md
reviewed-at: 840689b, with the uncommitted change of the L3 builder
---

# Instruction review: docs/playbooks/README.md

This records the instruction review of M4 slice L3's change to the playbook catalog, for its author and whoever works down it.

**In short:** 1 finding, none blocking: 1 contradiction.

## Scope

In scope: the uncommitted diff against 840689b to this page: the third way under "How to start a playbook", "Use a wrapper", on the review orchestrator's waiting wrapper. The rest of the page was read whole for lines the change makes stale.

Files read: the `wrappers` entry of `workspace.json`; `plugin/skills/` for a review-orchestrator wrapper, which has none; the `review` parsers in `wslib/runner.py`. Plan: `docs/plans/m4-fail-closed-guards-review-loop-and-evals.md`, sections "L3" and "L5", and "Later". Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/review-orchestrator.md` ("What exists today and what is planned").

Run: `python3 ws.py check` exited 0, with `wrappers` passing. Verified.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "Use a wrapper", the sentences on the waiting pages | Not blocking. The change drops "for M4's review machinery". "Three pages wait there: the review orchestrator, and tracker operations and git-host operations, for M8's providers" now reads as if all three wait for M8. Then "its wrapper still waits, as the `wrappers` entry says" points to an entry whose reason the page itself now contradicts. That entry says the orchestrator "runs by hand today, as its page says", and that its wrapper "waits for M4, which builds ... its review mark". The same sentence says those commands are built. The plan moves the entry to M6 in slice L5. Name the milestone the wrapper waits for and why, such as "until the milestone that proves it", and let L5 correct the entry's reason, or note here that the entry's reason is out of date until then. Verified: the `wrappers` entry printed from `workspace.json`; plan section "L5" and "Later". | fixed: the sentence says the review orchestrator waits on the machinery M4 is building, and that slice L5 moves its entry |

## Checked with no finding

- trigger: the catalog's Review row still sends a plain review request to the orchestrator. With no wrapper, that row and INDEX.md are its routes, as the sentence says. `review_gate`'s refusal names the page for an agent about to open a machinery pull request. Verified, read.
- enforcement: the Rules row on wrappers is unchanged, and `wrappers` passes with the orchestrator on the waiting list and no wrapper in `plugin/skills/`. Verified, run.
- placement: the sentence defers to the orchestrator's page for what is built and does not restate it. Verified, read.
- eval-case: a reference page; it asks no new behavior of an agent. Verified, read.
- step: the commands it names, `python3 ws.py review round` and `review mark`, exist as `ws.py review` subcommands. Verified, read.

## Re-check

A fresh session at the driver tier re-checked the page on 2026-11-30, at f34e739, where the fix round is committed: the page as `git diff 434f429 f34e739 -- docs/playbooks/README.md` changes it. Read at f34e739: the `wrappers` entry's `waiting` list in `workspace.json`; the plan's section "L5". Run: `python3 ws.py check`, exit 0, with `wrappers` passing.

| # | Verdict | Evidence |
|---|---|---|
| 1 | Partly settled; not blocking. | The sentence no longer says the orchestrator runs by hand. It names its commands as built and says the orchestrator waits "on the review machinery M4 is building". It then says the wrapper "waits until slice L5 of M4 moves its entry". The plan's L5 text says L5 "moves the review orchestrator's to M6". So after L5 the wrapper still waits, now for M6. A reader takes L5 as the end of the wait. The finding asked the page to name the milestone the wrapper waits for, and it names none. Say the wrapper waits for the milestone that proves the page, M6 once L5 moves the entry. Verified, read: the entry has `"for": "M4"` and a reason that says the page "runs by hand today"; the plan's L5 text. |

What a fix broke: nothing beyond finding 1's verdict.

What the first reading missed: nothing found.

## Re-check 2

A fresh session at the worker tier re-checked fix round 2 on 2026-11-30, at 108e228, all committed: the page as `git diff f34e739 108e228 -- docs/playbooks/README.md` changes it, the words "to M6" added to the wrapper sentence. Read at 108e228: the `wrappers` entry's `waiting` list in `workspace.json`; the plan's L5 text and its "Later" list. Run: `python3 ws.py check`, exit 0, with `wrappers` passing.

| # | Verdict | Evidence |
|---|---|---|
| 1 | Partly settled; not blocking. | The sentence now reads "its wrapper waits until slice L5 of M4 moves its entry to M6". M6 is named, but as where L5 moves the entry, and "waits until slice L5" still puts the end of the wait at L5. The plan's "Later" list says the wrapper itself comes in M6, "the milestone that proves" it. Say "its wrapper waits for M6, the milestone that proves the page; slice L5 of M4 moves its entry there". Verified, read: the entry still has `"for": "M4"`; the plan's L5 text moves it to M6; the plan's "Later" list places the wrapper in M6. |

What a fix broke: nothing found.

What the first reading missed: nothing found.

Author's disposition of re-check 2, in fix round 3: 1 fixed: the sentence says the wrapper waits for M6, the milestone that proves the page, and no longer names slice L5.

## Re-check 3

A fresh session at the driver tier re-checked fix round 3 on 2026-11-30, at b3acd7d, all committed: the page as `git diff 108e228 b3acd7d -- docs/playbooks/README.md` changes it, the wrapper sentence. Read at b3acd7d: the `wrappers` entry's `waiting` list in `workspace.json`; the review orchestrator's front matter; the plan's L5 text and its "Later" list. Run: `python3 ws.py check`, exit 0, with `wrappers` passing.

| # | Verdict | Evidence |
|---|---|---|
| 1 | Partly settled; not blocking. | The sentence now says "its wrapper waits for M6, the milestone that proves the page", which matches the orchestrator's `prove-by: M6` and the plan's "Later" list, and it no longer puts the end of the wait at slice L5. But the fix dropped the half of re-check 2's wording that tied the sentence to the manifest, "slice L5 of M4 moves its entry there". The `waiting` entry the same paragraph points to still says `"for": "M4"`, with "its wrapper waits for M4", and the paragraph's own earlier sentence says the orchestrator waits "on the review machinery M4 is building". A reader who checks the entry finds M4, and the page does not say why it differs. Add that slice L5 of M4 moves the entry to M6. Verified, read. |

What a fix broke: nothing beyond item 1.

What the first reading missed: nothing found.

Author's disposition of re-check 3, at the settle: 1 fixed: the sentence keeps that the wrapper waits for M6, the milestone that proves the page, and says slice L5 of M4 moves its waiting entry in `workspace.json` to M6.
