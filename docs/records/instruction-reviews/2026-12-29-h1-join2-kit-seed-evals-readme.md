---
kind: record
last-reviewed: 2026-12-29
covers: kit/seed/evals-README.md
reviewed-at: 21d4f8c, with the uncommitted change of the second H1 join's author
---

# Instruction review: kit/seed/evals-README.md

This records the instruction review of the kit's seed eval page as the second H1 join brings in the wider waiting list, for its author.

**In short:** 1 finding, not blocking: 1 contradiction. It may be settled by main's version of the page it cites.

## Scope

In scope: the page's change since the base commit `21d4f8c`, which is the end of the second paragraph under "The wrappers' selection cases", on the `wrappers` check's waiting list. The rest of the page was read for statements the change makes false. It was read as an instance gets it, at `evals/README.md`.

Read beside it: `AGENTS.md`, `INDEX.md`, the change in `.dispatch/change.diff`, `docs/extend-the-workspace.md`, `docs/playbooks/README.md`, `docs/parts.md` as changed, the L5 section of the M4 plan, `parts/wrappers.py`, `workspace.json` in part, and `kit/kit.json` by search. The other pages the contract and the index link to were not opened.

The folder holds the branch's commit, not the join. Main's newer `parts/wrappers.py` is not in it, nor any newer `docs/extend-the-workspace.md`. Claims that rest on them are marked inferred. The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "The wrappers' selection cases", "The check's waiting list is for the kit's own pages, as `docs/extend-the-workspace.md` says" | Not blocking. In this folder that page does not say so. Its step 5 sends any "page whose wrapper waits for M4's review machinery or M8's providers" to the waiting list, "a wait for any other milestone needs the `wrappers` part changed as well", and its Rules row lets a new core page land without a wrapper when the list names it. None of these limits the list to the kit's pages. An instance's agent reading both gets two answers on whether its own page may wait. Verified: both pages here. Inferred: that main's version may say it, since slice L5 widened the check and this change shows only pages both sides edited. The author settles it by reading the joined page: if it says the list is for the kit's pages, decline this finding and name the sentence; if not, add the sentence there or drop "as `docs/extend-the-workspace.md` says" here. No check compares the two. | declined: main's version of `docs/extend-the-workspace.md`, which this join brings, says it in step 5: "Only when an approved plan of the kit's says that one of the kit's own pages waits for a later milestone does that page go on the waiting list" |

## Checked with no finding

- step: the instruction, to give a page of yours its wrapper, can be followed: the sentence before it says where the wrapper goes, what it is named and which cases it needs. Verified.
- trigger: the **In short** line does not mention the waiting list and is still true. Verified.
- enforcement: "The check itself does not tell the two apart" says plainly that nothing enforces the limit, which is true of the check here: it reads an entry's page, milestone and reason, never who wrote the page. Verified: `run` in `parts/wrappers.py`. That the newer check still does not is inferred.
- placement: the sentence follows the rule it qualifies. Verified.
- eval-case: the page is not a playbook or a how-to, and the sentence keeps what the page asked before: a page of the instance's own gets a wrapper. Verified.

Also checked: the reference is a backticked path from the top of the workspace, which exists in an instance, since the page it names is one the kit gives. Verified that no rule in `kit/kit.json` names it apart; that it falls under the synced pages is inferred.
