---
kind: record
last-reviewed: 2026-12-05
covers: docs/playbooks/review-orchestrator.md
reviewed-at: c15dcce, with the uncommitted change of the M4 slice L7 author
---

# Instruction review: docs/playbooks/review-orchestrator.md

This records the instruction review of M4 slice L7's fix round to the review orchestrator, for its author and whoever works down it.

**In short:** 1 finding, 0 blocking: 1 enforcement.

## Scope

In scope: the uncommitted diff against c15dcce to this page, as `.dispatch/change.diff` holds it. In "The template files", it adds red team review's outside check to the list of template files. It also says `python3 ws.py dispatch` refuses a file whose `shell: yes` line says its session needs a shell, such as the outside check's. The rest of the page was read for lines the change makes stale: "When it runs, and which page wins" and "Rules".

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/red-team-review.md` as the author left it, `wslib/templates/` (its file list and `red-team-milestone.txt`), `wslib/dispatch_template.py` (`HEADER` and `Template`) and `parts/dispatch_templates.py`.

This session had no shell, so it ran nothing. Each verified mark rests on reading the files named. The working folder held commit c15dcce with the guidance pages copied in, and nothing else uncommitted. Where a finding rests on code or a template file, it is judged against c15dcce, as the playbook's step 2 says. A change to that code that the author has not committed would answer it.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | enforcement | "The template files" | Not blocking. The section now says `python3 ws.py dispatch` "refuses a file whose `shell: yes` line says its session needs a shell ... such as the outside check's". At c15dcce no such refusal exists. The `HEADER` pattern in `wslib/dispatch_template.py` accepts only `about`, `tier`, `cap`, `page`, `closes`, `close`, `writes`, `carries`, `diff`, `input` and `owes`, so a `shell: yes` line makes a file fail to parse as "not a header line"; it does not refuse a dispatch. `wslib/templates/red-team-milestone.txt`, the outside check's file, has no `shell:` line. The stated enforcement is false at this commit, and the example given for it does not hold. Verified, read: both files. Commit the header key, the refusal and a case that shows it with this page, or drop the sentence until they exist. | fixed: as the red team review's row 3; the header key, the refusal and its test are in this commit. |

## Checked with no finding

- contradiction: the added template file exists, `wslib/templates/red-team-milestone.txt`. Its `page:` line names `docs/playbooks/red-team-review.md#the-outside-checks-template`, the anchor this section now links. Verified, read. That file's text and the printed template differ; that is red team review's record's finding 2, on the page that prints it.
- step: the section's command, `python3 ws.py dispatch TEMPLATE --tier TIER --input NAME=VALUE`, is unchanged, and both new links resolve to headings on red team review. Verified, read.
- trigger: the purpose sentence, the **In short** line, the "which page wins" table and INDEX.md's row are unchanged; the change touches no routing text. Verified, read.
- placement: the refusal is a fact of the dispatch command, stated in the section that describes it, which the `dispatch_templates` check names as its rule's page. Verified, read: `parts/dispatch_templates.py` `PAGE`.
- eval-case: the page is marked `proof: unproven` with `prove-by: M6`. Verified, read: its front matter.
