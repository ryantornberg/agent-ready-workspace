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
