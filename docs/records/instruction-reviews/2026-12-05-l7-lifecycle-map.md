---
kind: record
last-reviewed: 2026-12-05
covers: docs/lifecycle-map.md
reviewed-at: 88b1725, with the uncommitted change of the M4 slice L7 author
---

# Instruction review: docs/lifecycle-map.md

This records the instruction review of M4 slice L7's change to the lifecycle map, for its author and whoever works down it.

**In short:** 1 finding, none blocking: 1 enforcement.

## Scope

In scope: the uncommitted diff against cec5308 to this page. It states under "How to read it" that the `lifecycle_map` check holds the page, rewrites the Planned cells of the Review row and the "Keeping the guidance true" row, and splits the first rules-table row into one tagged with the check's cases and one left `prose`. The rest of the page was read for lines the change, or the code commit 88b1725 under it, makes stale.

Code read at 88b1725: `parts/lifecycle_map.py` (`kind_of`, `rows`, `run`), `parts/lifecycle_map.cases.json`, the `lifecycle_map` entry in `workspace.json`, `wslib/snapshot.py` (`paths`, `pages`) and `wslib/markdown.py` (`prose_lines`, `links`, `resolve`). Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/layout.md` "Archiving a page", `docs/decisions/0015-retired-pages-move-to-an-archive.md`, `docs/playbooks/review-orchestrator.md`, `README.md` "Limits", and slice L7 of `docs/plans/m4-fail-closed-guards-review-loop-and-evals.md`.

This session had no shell, so nothing was run. Each verified mark rests on reading the files named.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | enforcement | "How to read it", the paragraph under the State table; the first row of "Rules" | Not blocking. The rule says "A commit that adds or archives a playbook or how-to updates its row here" and tags it with `lifecycle_map#a row that links an archived page fails`, and the paragraph says the check "fails a commit that breaks either". For an archived how-to the check does not hold that. A how-to lives at `docs/<name>.md`, and layout's "Archiving a page" leaves a tombstone at its old path, because only a kind's own folder, such as `docs/playbooks/`, leaves none. The map's row still links that old path, which is now the tombstone, a reference page outside `archive/`, so `run` neither finds an archived link nor misses a procedure, and the commit passes with the row unchanged. `docs/parts.md`'s row for the part and the module's docstring both name this gap. This page states it as enforced. An archived playbook is held, but by `links`, since nothing is left at its old path. Either name the tombstone gap here and keep `prose` for the archive half of the rule, or have the check fail a row that links a tombstone. Verified, read: `run` tests only `place[0].startswith(ARCHIVE)` and `set(procedures) - linked`; layout's "Archiving a page"; decision 0015's tombstone exception; the `lifecycle_map` row in `docs/parts.md`. | fixed: the paragraph now names what the check fails and the tombstone it does not catch, and the rule is split: the add half and a link under `archive/` keep the check's tags, and taking out the link to an archived page's old path, tombstone included, is `prose`. |

## Checked with no finding

- contradiction: the Review row's new Planned cell, a pinned repository's review loop in M6 with this repository's mark and gate built in M4, matches the review orchestrator's table row ("In this repository only; a pinned repository's pull requests wait for M6") and README's "The review gate and its mark cover this repository only". The "Keeping the guidance true" row's "Nothing more" matches L7's plan entry for the check. Verified, read.
- step: the page asks for no action beyond the rows its rules name, and every page under `docs/` whose kind is `playbook` or `how-to`, 44 of them, is linked from a table row here, so the check has nothing to fail today. Verified, read: a search for `^kind: (how-to|playbook)` under `docs/`, matched against each row's links. That the check passes on the tree is inferred, since it was not run.
- trigger: the purpose line and **In short** line are unchanged and still describe the page; the new sentence sits under "How to read it", where a reader learns what holds the page. Verified, read.
- placement: the statement that a check holds the map sits on the map itself, and the part's own limits sit on `docs/parts.md`, its owner. Verified, read.
- eval-case: the page is a reference page with no proof state. The behavior it asks for, a row for each procedure, is held by the check's cases, and the procedure that asks it of an agent, `docs/extend-the-workspace.md`, is unproven with `prove-by: M5`. Verified, read.
