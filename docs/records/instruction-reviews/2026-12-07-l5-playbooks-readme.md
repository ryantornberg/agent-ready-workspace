---
kind: record
last-reviewed: 2026-12-07
covers: docs/playbooks/README.md
reviewed-at: d13246f, with the uncommitted change of the m4/l5 author
---

# Instruction review: docs/playbooks/README.md

This records the instruction review of slice L5's change to the playbook catalog, for its author and whoever works down it.

**In short:** 1 finding, none blocking: 1 contradiction.

## Scope

In scope: the diff against d13246f to this page. That is the teach-back row of "The catalog", the third way under "Three ways to follow a playbook", and the rules row on wrappers and the waiting list. The rest of the page was read for lines the change touches.

Read beside it: `AGENTS.md`, `INDEX.md`, the teach-back playbook, the review orchestrator, `parts/wrappers.py` and its cases, the `wrappers` entry in `workspace.json`, and the list of wrappers in `plugin/skills/`. Nothing was run: this session has no shell.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "Three ways to follow a playbook", item 3 | Not blocking. The page says "Four pages wait there" and names teach-back among them. At d13246f the `waiting` list in `workspace.json` holds three entries: the review orchestrator for M6, and tracker operations and git-host operations for M8. Teach-back has neither an entry nor a wrapper, so the `wrappers` check would fail it as a core procedure with no wrapper. Add its entry, for M6, in the commit that adds the page. Not blocking, since that check refuses the commit until it is there. Verified, read: `workspace.json`, `plugin/skills/` and the loop over procedures in `parts/wrappers.py`. Whether the author holds the entry uncommitted cannot be seen from here. | fixed: the entry, for M6, is committed with the page |

## Checked with no finding

- step: "Until then, reach each through its row above" works: each of the four pages has a row in the catalog. Verified, read.
- trigger: the new row names both moments the page runs, limits the second to where a person publishes, and says that the person runs it and an agent only asks. It does not overlap the red team review row, which is a critic attacking the plan. Verified, read.
- enforcement: the five cases the changed rules row cites exist, and "a waiting entry for a past milestone, for none, or for a lane page fails" shows the clause "which is not before those being built". Verified, read: the case expects M3 refused while M4 is being built.
- placement: the row says when to use the page and restates none of its steps. It sits after red team review, the order the feature ladder and the hand-off plan template give. Verified, read.
- eval-case: a reference page. The page the new row routes to is unproven with `prove-by: M6`, as the row says. Verified, read.
