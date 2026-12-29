---
kind: record
last-reviewed: 2026-12-09
covers: docs/playbooks/review-orchestrator.md
reviewed-at: a2345fb, with the uncommitted change of the author of the follow-up to M4 slice L5
---

# Instruction review: docs/playbooks/review-orchestrator.md

This records the third instruction review of the review orchestrator in the follow-up to M4 slice L5, for its author and whoever settles its findings.

**In short:** no findings.

## Scope

In scope: the diff against a2345fb to this page, in `.dispatch/change.diff`. It adds one sentence at the head of "The template files": "Collect each round before you commit or merge a change to one of these files, as [collecting](../../playbooks/review-orchestrator.md#collecting) says: a round collected after it may no longer match its prompts." The section "Collecting", which the sentence links, and the rest of "The template files" were read for agreement.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/procedure-endings.md` and `docs/playbooks/instruction-review.md`. The page's front matter marks it `proof: unproven`, `prove-by: M6`. The reviewer read files with its read and search tools only, and ran no command, test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: "Collecting" says the collector "judges the stored replies against the templates in the working copy, so after a template changes, a stored prompt no longer matches and its reply is refused", and ends "collect each round before you commit or merge a change to a template". The new sentence says the same, and links there. Verified, read.
- step: the anchor `#collecting` matches the heading "### Collecting" on this page. "These files" refers to the template files that the section's heading and its next sentence name. Verified, read.
- trigger: the change alters no **In short** line, purpose line or index row. Verified, read.
- enforcement: the sentence states no must or never. It gives an order of steps and links its reason. Verified, read.
- placement: the sentence links the rule in "Collecting" rather than restating it, and sits in the section a person editing a template file reads. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M6`. Verified, read.
