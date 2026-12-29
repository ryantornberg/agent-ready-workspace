---
kind: record
last-reviewed: 2026-12-29
covers: docs/size-the-work.md
reviewed-at: 21d4f8c, with the uncommitted change of the second H1 join's author
---

# Instruction review: docs/size-the-work.md

This records the instruction review of size the work as the second H1 join brings in teach-back at plan approval, for its author.

**In short:** 1 finding, not blocking: 1 step.

## Scope

In scope: the page's change since the base commit `21d4f8c`. That is step 2 of "The feature ladder", and the Slice row of the table under "The four phases". The rest of the page was read for statements the change makes false.

Read beside it: `AGENTS.md`, `INDEX.md`, the change in `.dispatch/change.diff`, `docs/templates/hand-off-plan.md` as changed, the README as changed, decision 0023, and the L5 and L6 sections and the approval line of the M4 plan. The other pages the contract and the index link to were not opened.

The folder holds the branch's commit, not the join. `docs/playbooks/teach-back.md`, which both changed places link, is not in it. Claims that rest on it are marked inferred. The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "The feature ladder", step 2, "Then ask the person to explain it back, as teach-back says, and to approve it" | Not blocking. The step has one outcome for a "no", "If the person does not approve, stop and report", and none for a person who approves but does not explain the plan back, puts it off, or leaves a gap the grader finds. An agent cannot tell whether `status: approved` may be set then. The case is real: M4's own plan was approved with its teach-back deferred to a later session. The page's text on its two gates, and the Rules row on them, ask only for the approval, which suggests teach-back does not hold the build, but the page does not say so. Verified: the step, the four phases table, the Rules table, and the approval line of the M4 plan. Inferred: that the teach-back page does not settle it, since the page is not in this folder. Suggested: one sentence after "approve it", such as "Default: the approval decides; when the person approves without the teach-back, note that on the approval line and go on", or, if teach-back is to hold the approval, "without a passed or skipped teach-back, stop and report". | declined: `docs/playbooks/teach-back.md`, which the step links and this join brings, gives the default in its step 2: "A person may still approve or publish without one: then say in the plan's approval line, or in your report, that no teach-back was given." |

## Checked with no finding

- contradiction: step 2 and the Slice row put the same steps in the same order: red team, triage, teach-back, approval. Rule 5 of the hand-off plan template agrees. "A person holds two gates" still holds, since teach-back comes before the second gate and is not named as a third. Verified.
- trigger: the purpose line and the **In short** line still fit, and a change that passes the gate still skips the ladder and so this step. Verified.
- enforcement: the change adds no must or never. The Rules row on approval is unchanged and tagged `prose`. Verified.
- placement: the method is linked, not restated. Verified.
- eval-case: the page and both its sections are unproven, with `prove-by: M9`. Verified.

Also checked: the link to `docs/playbooks/teach-back.md` has no target in this folder. Inferred that the join brings it; the `links` check fails the commit if it does not.
