---
kind: record
last-reviewed: 2026-12-29
covers: docs/templates/hand-off-plan.md
reviewed-at: 21d4f8c, with the uncommitted change of the second H1 join's author
---

# Instruction review: docs/templates/hand-off-plan.md

This records the instruction review of the hand-off plan template as the second H1 join brings in teach-back before approval, for its author.

**In short:** 1 finding, not blocking: 1 step.

## Scope

In scope: the page's change since the base commit `21d4f8c`, which is rule 5 of "How to use it". The rest of the page, its skeleton included, was read for statements the change makes false.

Read beside it: `AGENTS.md`, `INDEX.md`, the change in `.dispatch/change.diff`, `docs/size-the-work.md` and the README as changed, the L5 section and the approval line of the M4 plan, and this page's record of 2026-12-07. The other pages the contract and the index link to were not opened.

The folder holds the branch's commit, not the join. `docs/playbooks/teach-back.md`, which the rule links, is not in it. Claims that rest on it are marked inferred. The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "How to use it", rule 5, and the skeleton's "Approval" section | Not blocking. The rule puts the teach-back before the approval, and says nothing for a person who approves without it. The skeleton's "Approval" section has a form for the approval only, so a plan cannot show that its teach-back passed, was skipped or was put off, and a building session reading the plan cannot tell. M4's own plan met this: its approval line adds in free words that the teach-back is deferred. Verified: the rule, the skeleton and that line. Inferred: that the teach-back page gives no form for the plan itself, since the page is not in this folder; the README says the mark is a file of its own. Suggested: state the default in the rule, the same one as step 2 of the feature ladder, and add to the skeleton's "Approval" section "Teach-back: <passed, skipped or deferred, with the reason>". The matching gap in the ladder is in `docs/size-the-work.md`'s record of this date. | declined: `docs/playbooks/teach-back.md`, which the step links and this join brings, gives the default in its step 2: "A person may still approve or publish without one: then say in the plan's approval line, or in your report, that no teach-back was given." |

## Checked with no finding

- contradiction: rule 5 agrees with step 2 of the feature ladder and with the four phases table. The purpose line's "That approval is the only one the building sessions need" still holds, since a teach-back is not an approval. Verified.
- trigger: the purpose line and the **In short** line are unchanged and still fit. Verified.
- enforcement: the change adds no must or never, and the Rules table's rows are untouched. Verified.
- placement: the rule links the method and does not restate it. Verified.
- eval-case: a template carries no proof mark, and the ladder that asks for the same step is unproven, with `prove-by: M9`. Verified.

Also checked: the link to `docs/playbooks/teach-back.md` has no target in this folder. Inferred that the join brings it; the `links` check fails the commit if it does not.
