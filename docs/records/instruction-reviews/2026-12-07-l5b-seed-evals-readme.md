---
kind: record
last-reviewed: 2026-12-07
covers: kit/seed/evals-README.md
reviewed-at: 021a80e, with the uncommitted change of the author
---

# Instruction review: kit/seed/evals-README.md

This records the instruction review of the waiting-list change to the seeded eval page, for its author and whoever works down it.

**In short:** 0 findings.

## Scope

In scope: the uncommitted diff against 021a80e to this page. Under "The wrappers' selection cases", it replaces the claim that the waiting list "takes only the kit's own milestones" with what the list is for and what the check does not judge. The page was read as an instance holds it, at `evals/README.md`. The rest was read for lines the change makes stale.

Read in the worktree: `parts/wrappers.py`, the case names in `parts/wrappers.cases.json` that concern the waiting list, the `wrappers` entry in `workspace.json`, and `kit/kit.json`. Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/extend-the-workspace.md` and `docs/playbooks/README.md`.

This session has no shell, so no check or test was run, and no instance was made. "Verified" below means read in the file named.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the new text agrees with step 5 of extend the workspace, which puts a page on the waiting list only when an approved plan of the kit's says that one of the kit's own pages waits. The sentence it replaces was false: `_waits` in `parts/wrappers.py` takes any milestone not before the first being built, and an instance starts with an empty `building` list, so any milestone passes there. Verified, read.
- step: the instruction is to give the page its wrapper, and the sentence before it says where the wrapper goes, its name and its cases. The page it names, `docs/extend-the-workspace.md`, is under `docs/`, which the kit syncs to every instance. Verified, read.
- trigger: the paragraph still opens with the condition it applies to, a playbook or how-to the team adds with no `lane` key. The **In short** line is unchanged. Verified, read.
- enforcement: the text says the check does not tell a kit page from a team's own, which is true: `run` in `parts/wrappers.py` asks only for a core procedure, a milestone and a reason. The check's own message for a page with no wrapper also offers the waiting list, and this text tells a team not to take that offer. Verified, read.
- placement: the rule stays on extend the workspace, and this page names it in one sentence, at the point where a team adds a page. Verified, read.
- eval-case: the change asks no new behavior of an agent; a page of the team's own needed its wrapper before it too. Verified, read.
