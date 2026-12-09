---
kind: record
last-reviewed: 2026-12-08
covers: docs/parts.md
reviewed-at: f4390e2
---

# Instruction review: docs/parts.md

This records the instruction review of the parts page as M4 slice L5 joins main at db61276, for the slice's author.

**In short:** no findings.

## Scope

In scope: the diff against db61276 to this page, in `.dispatch/change.diff`. It changes one row of the edit ledger's command table, which now names `python3 ws.py teach-back`, and three rows of "The parts here": `wrappers`, `review_records` and `person_only`. The `review_gate`, `dispatch_templates` and `lifecycle_map` rows were read in the diff's context for lines that disagree with them. The rest of the page was not read in full.

Read beside it: `AGENTS.md`, `INDEX.md`, the playbook catalog, the teach-back playbook and the review orchestrator. Code read: `wslib/teachback.py`, `ledgers.record` as `wslib/collect.py` and `wslib/dispatch.py` call it, by search and in part, the diffs of `parts/wrappers.py`, `parts/review_records.py`, `parts/review_gate.py` and `parts/person_only.py`, and the case names those parts' case files hold for this change.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the teach-back's mark is written through the collector's own writer, which records it in the edit ledger, as the table says. `wrappers` refuses a waiting entry for a milestone before the first one being built, which is the row's "past milestone". `person_only` lists the four commands the row lists. Verified, read.
- step: the rows ask no action of an agent, the command exists in `wslib/runner.py`, and the links in the changed rows name headings that exist. Verified, read.
- trigger: `INDEX.md` routes a refusal named by its part to "The parts here", where all three rows are. Verified, read.
- enforcement: there is a case for each changed claim: a waiting entry for a past milestone, an edit tool's write of a teach-back mark, and an agent's `ws.py teach-back`. Verified, read: their names. Inferred: they pass; not run.
- placement: each change sits on the row of the part or command it describes, and the page is not in the always-loaded layer. Verified, read.
- eval-case: the README's table lists the page as unproven with M4 as its milestone. Verified, read.
