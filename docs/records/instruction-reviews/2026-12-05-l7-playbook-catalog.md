---
kind: record
last-reviewed: 2026-12-05
covers: docs/playbooks/README.md
reviewed-at: 88b1725, with the uncommitted change of the M4 slice L7 author
---

# Instruction review: docs/playbooks/README.md

This records the instruction review of M4 slice L7's change to the playbook catalog, for its author and whoever works down it.

**In short:** 1 finding, none blocking: 1 trigger.

## Scope

In scope: the uncommitted diff against cec5308 to this page, which widens the red team review row's "Use it when" cell to "or a milestone needs its outside check before sign-off". The rest of the page was read for lines the change, or the `lifecycle_map` check in 88b1725, makes stale: "Before you pick one", the catalog's stage note, "Lane drafts", "Three ways to follow a playbook" and "Rules".

Pages and files read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/red-team-review.md`, `plugin/skills/red-team-review/SKILL.md`, `docs/templates/milestone-record.md`, `docs/milestones/m3.md` "Outside checks", slice L7 and "Closing" of `docs/plans/m4-fail-closed-guards-review-loop-and-evals.md`, `parts/lifecycle_map.py`.

This session had no shell, so nothing was run. Each verified mark rests on reading the files named.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | trigger | "The catalog", the red team review row | Not blocking. The row now sends a milestone's outside check to red team review, but the page it opens does not serve one yet. `docs/playbooks/red-team-review.md` as it stands at 88b1725 is for "a finished hand-off plan, with its spec, or a requirements document". Its step 1 says to confirm the document is one of those, "If it does not fit, or is not finished, stop and report why". Its template asks for one document path and its sources, and says nothing of re-running the commands a milestone record cites. An agent routed here for a sign-off stops at step 1. The wrapper's description, `plugin/skills/red-team-review/SKILL.md`, still fires only on a plan or requirements document, so the catalog and the wrapper now disagree on when the playbook applies. The row also sits under "Before building", a stage a sign-off check is not in. M4's plan lists "Red team review's second form ... for a milestone's outside check" as a piece of slice L7 still to land on that page. Land the page's form, and the wrapper's description, in the same commit as this row, or hold the row until they land. Verified, read: red team review's purpose line, "When it runs" and step 1; the wrapper's description; L7 in the plan. That the page's form is still to come in this slice is inferred from the plan. | fixed in part: the catalog row lands in the same commit as red team review's second form, a section "A milestone's outside check" with its template, and step 1 and step 3 now take a milestone's record. Declined in part, the wrapper's description: a milestone's outside check is started from a plan's closing, which names this page, not from a free request a wrapper must route, and a description change moves selection for every session. The row stays under "Before building", since the page's main use is there; the row names the sign-off use. |

## Checked with no finding

- contradiction: the row's new clause agrees with M3's milestone record and M4's plan, both of which run a fresh-session red team among a milestone's outside checks before sign-off. Verified, read.
- step: the page asks no steps of its own; each row links a page that exists. Verified, read.
- enforcement: "Rules" still says no check catches a playbook missing from this catalog, which stays true: `lifecycle_map` holds the lifecycle map, not this page. Verified, read.
- placement: the catalog names when to use the playbook and points at its page, without restating its steps, as "The page is canonical" asks. Verified, read.
- eval-case: the page is a reference page with no proof state. Red team review is marked unproven with `prove-by: M9`. Verified, read.
