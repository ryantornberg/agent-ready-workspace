---
kind: record
last-reviewed: 2026-12-07
covers: docs/extend-the-workspace.md
reviewed-at: d13246f, with the uncommitted change of the m4/l5 author
---

# Instruction review: docs/extend-the-workspace.md

This records the instruction review of slice L5's change to extend the workspace, for its author and whoever works down it.

**In short:** 2 findings, none blocking: 1 contradiction, 1 trigger.

## Scope

In scope: the diff against d13246f to this page, which is the sentence in step 5 on a page whose wrapper waits. The rest of the page was read for lines that sentence touches, the rules table among them.

Read beside it: `AGENTS.md`, `INDEX.md`, the playbook catalog, `parts/wrappers.py` and its cases on waiting entries, the `wrappers` entry in `workspace.json`, the list of wrappers in `plugin/skills/`, and `kit/seed/evals-README.md`. Nothing was run: this session has no shell.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | trigger | Step 5, the bullet on the wrapper | Not blocking. The waiting list is now for "a page whose wrapper waits for a later milestone, such as the one that proves it". Step 4 gives every new playbook and how-to a later milestone that proves it, so the condition fits every new core page, and the sentence no longer says when a wrapper should wait. An author can read it as leave to ship any unproven page with no wrapper and no selection cases. The practice is the opposite: architecture review, the reuse checklist, impact analysis and handoff are all unproven with `prove-by: M6`, and each has a wrapper. The old text named two fixed reasons. Give the reason that justifies a wait, and a default, such as: add the wrapper unless an approved plan says the page waits. Verified, read: the front matter of those four pages, and `plugin/skills/`. | fixed: the wrapper is the default, and only an approved plan makes a page wait |
| 2 | contradiction | Step 5, the same sentence, against `kit/seed/evals-README.md` | Not blocking. The seed eval page, which becomes an instance's own, says the waiting list "takes only the kit's own milestones, so a page of yours cannot wait there". This page now sends any page that waits for a later milestone to that list, and the check accepts any milestone not before the first one being built. An instance's author who reads both gets opposite answers. Correct the seed page, or say here that the list is for the kit's own pages. Verified, read: the seed page and `_waits` in `parts/wrappers.py`. That an instance's own entry would pass is inferred from `_waits`. | fixed: the sentence says the list is for the kit's own pages, as the seed page does |

## Checked with no finding

- step: the sentence names the file, the entry and the kind of change it is. Dropping the clause on changing the part is right, since the check now takes any later milestone. Verified, read: the case "a waiting entry may name any later milestone (M4 slice L5)".
- enforcement: the rules row on the wrapper already allows for the waiting list, and its three cases exist. Verified, read.
- placement: the catalog holds what a wrapper is and which pages wait; this page holds what an author adds. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M5`. Verified, read.
