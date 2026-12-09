---
kind: record
last-reviewed: 2026-12-05
covers: docs/glossary.md
reviewed-at: c15dcce, with the uncommitted change of the M4 slice L7 author
---

# Instruction review: docs/glossary.md

This records the instruction review of M4 slice L7's fix round to the glossary, for its author and whoever works down it.

**In short:** 1 finding, 0 blocking: 1 contradiction.

## Scope

In scope: the uncommitted diff against c15dcce to this page, as `.dispatch/change.diff` holds it. It widens the "Red team" row to a milestone's record before its sign-off. The rest of the page was read in full for rows the change, or the pages read beside it, make stale.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/red-team-review.md`, `docs/decisions/0007-the-kit.md` and `docs/adopt-the-workspace.md` as the author left them, and `kit/kit.json`.

This session had no shell, so it ran nothing. Each verified mark rests on reading the files named.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | The table, the row "Kit" | Not blocking. The row says the kit is "Planned in slice C8 of M3". Decision 0007 is `status: accepted` and describes `python3 ws.py adopt`, `drift`, `upgrade` and the lock as working. Adopt the workspace tells a team to run `python3 ws.py adopt PATH` in its step 1, and `kit/kit.json` and the kit's seeds exist. The glossary is also a seeded file, so an instance starts with the stale row. This row is outside the diff; the change to the neighbouring "Red team" row is what brought this review to the page. Verified, read: decision 0007's front matter and "Decision"; adopt the workspace "The kit" and step 1; `kit/kit.json`, the rule `{"path": "docs/glossary.md", "class": "seeded"}`. Drop "Planned in slice C8 of M3" and link decision 0007. | fixed: the row drops "Planned in slice C8 of M3" and links decision 0007. |

## Checked with no finding

- step: the page is a reference with no steps. The widened "Red team" row's link, `playbooks/red-team-review.md`, resolves. Verified, read.
- trigger: the purpose sentence and **In short** line are unchanged, and the "Red team" row now matches red team review's purpose sentence, which names a plan, a requirements document or a milestone before sign-off. Verified, read.
- enforcement: the page states no must or never, before or after the change, so no rules row is owed. Verified, read.
- placement: the row defines the word and links the page that owns the procedure, without restating its steps. Verified, read.
- eval-case: a reference page asks no behaviour of an agent. Verified, read: `kind: reference`.
