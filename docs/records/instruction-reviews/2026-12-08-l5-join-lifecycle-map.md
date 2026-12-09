---
kind: record
last-reviewed: 2026-12-08
covers: docs/lifecycle-map.md
reviewed-at: f4390e2
---

# Instruction review: docs/lifecycle-map.md

This records the instruction review of the lifecycle map as M4 slice L5 joins main at db61276, for the slice's author.

**In short:** no findings.

## Scope

In scope: the diff against db61276 to this page, in `.dispatch/change.diff`. It links teach-back in two rows of "By stage", "Design and plan" and "Pull request and merge", and adds M6 to each row's State. The other rows, and the "Review" row that main's side rewrote between the two, were read for lines that disagree with them.

Read beside it: `AGENTS.md`, `INDEX.md`, the teach-back playbook, the playbook catalog, git-host operations, the README's table of proven and unproven pages in the diff, and the `lifecycle_map` row of parts.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: teach-back's front matter says `prove-by: M6`, which both State cells now name. The milestones the catalog gives for the other playbooks in the two rows, M4, M8 and M9, are still there. The "Review" row says the review mark and its gate were built in M4, which is so. Verified, read.
- step: the page asks no step of an agent but to keep its rows true, and the two links resolve. Verified, read.
- trigger: the playbook runs before a plan's approval and before a person's pull request is published, so each of the two rows is a stage where a reader needs it. The purpose line and the **In short** line are unchanged and still true. Verified, read.
- enforcement: the rule on a row for each playbook names two cases of `lifecycle_map`, and the page has its row in the same change as the playbook. Verified, read. Inferred: the check passes; not run.
- placement: each row holds a link and a state, and no step of the playbook. Verified, read.
- eval-case: the page is a reference page, and the change asks no new behavior of an agent. Verified, read.
