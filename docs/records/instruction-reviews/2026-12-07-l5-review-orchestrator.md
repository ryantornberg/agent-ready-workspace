---
kind: record
last-reviewed: 2026-12-07
covers: docs/playbooks/review-orchestrator.md
reviewed-at: d13246f, with the uncommitted change of the m4/l5 author
---

# Instruction review: docs/playbooks/review-orchestrator.md

This records the instruction review of slice L5's change to the review orchestrator, for its author and whoever works down it.

**In short:** 1 finding, none blocking: 1 trigger.

## Scope

In scope: the diff against d13246f to this page, which is the first sentence of "The template files". The whole page was read for lines the teach-back mark and its dispatch records touch: "The round" on the cap, "Collecting" and "The mark" among them.

Read beside it: `AGENTS.md`, `INDEX.md`, the teach-back playbook, decision 0024, `wslib/teachback.py`, `wslib/mark.py`, `wslib/dispatch.py`, `parts/person_only.py` and the headers of every file in `wslib/templates/`. Nothing was run: this session has no shell.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | trigger | "The template files", its first two sentences | Not blocking. The first sentence now lists teach-back's two templates with the rest. The next says `python3 ws.py dispatch TEMPLATE` sends a fresh session the file's text, with no exception. Only `python3 ws.py teach-back`, which a person runs, is meant to send those two. An agent reading this section can start `teach-back-grader` itself, with an explanation file it wrote. Nothing refuses it: `person_only` reads the `teach-back` command, not `dispatch`. No mark can come of it, but it spends a driver-tier session and leaves a record that looks like a try. Say here that those two are sent by `python3 ws.py teach-back` alone. Verified, read: `PERSON_ONLY` in `parts/person_only.py`, `command` in `wslib/dispatch.py`, and the label check in `verify` in `wslib/teachback.py`, which turns such a session away. | fixed: the section says only the person's command sends the two |

## Checked with no finding

- contradiction: the teach-back mark sits in the review mark's folder and is not read as one, since `marks` in `wslib/mark.py` takes only a name of 12 hex characters and `.json`. Teach-back dispatch records do not stop `review mark` or count against the cap, so "The mark" and "The round" still hold. The round's last sentence names the instruction review and the red team as sessions outside the cap; a teach-back session is another, and the sentence does not claim to be a full list. Verified, read.
- step: the changed sentence adds no step, and its link resolves to the heading "The grader's template". Verified, read.
- enforcement: the sentence that a page prints its file word for word is tagged `dispatch_templates` in the rules table. That the two teach-back files lack the `page:` line the check reads is finding 7 of the teach-back page's record. Verified, read.
- placement: the section lists each template and links the page that prints it, and restates none of teach-back's steps. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M6`. Verified, read.
