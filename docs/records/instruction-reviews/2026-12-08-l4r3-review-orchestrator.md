---
kind: record
last-reviewed: 2026-12-08
covers: docs/playbooks/review-orchestrator.md
reviewed-at: 0323e5c, with the uncommitted change of the M4 slice L4 author
---

# Instruction review: docs/playbooks/review-orchestrator.md

This records the instruction review of M4 slice L4's third fix round on the review orchestrator, for its author.

**In short:** 2 findings, none blocking: 1 step, 1 enforcement.

## Scope

In scope: the uncommitted diff against 0323e5c to this page, in `.dispatch/change.diff`. It changes:

- the **In short** line, the paragraph after the steps that starts "Stop when the report is written", and the blocking-row condition under "The mark": a declined blocking row of the marked round also names where the defect now lives;
- "Collecting": where a re-check line's verdict stands, and when a later `reopened` makes the reply not complete;
- "The finding lifecycle", the decline rule: how to write a folder, and when a file in a pinned repository counts;
- the same table's deferral rule: a branch whose records are all at commits HEAD no longer holds needs `--record`.

The rest of the page was read for lines that disagree with these. Finding 1 also concerns "The re-check template", which the diff does not touch.

Read in the working folder, which holds 0323e5c: `wslib/mark.py` (`Held`, `Checks`, `declined_without_basis`, `declined_without_home`, `refusals`), `wslib/defects.py`, `wslib/collect.py` (`judge`, `_verdict`, `_judge_recheck`, `state`, `grades`), `wslib/dispatch.py` (`replied`), `wslib/templates/review-recheck.txt`, `tests/test_finding_lifecycle.py`, and the re-check tests of `tests/test_review_collect.py` and the blocking-row tests of `tests/test_review_mark.py`. Pages read beside it: `AGENTS.md`, `INDEX.md`, `README.md`, `docs/code-review.md`, `docs/orchestration.md`, `docs/procedure-endings.md`, `docs/templates/defect-register.md`, `docs/records/defects.md`, `docs/playbooks/architecture-review.md`, and the page's earlier records `2026-12-07-l4r2-review-orchestrator.md` and `2026-12-07-l4-join-review-orchestrator.md`.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a session would write is marked inferred.

Recorded elsewhere: the lifecycle's decline rule does not say that a declined security or architecture row also needs a ticket shown or an acceptance, which "The mark" does say. It is finding 1 of `2026-12-08-l4r3-architecture-review.md`, whose new sentence sends an author here.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "Collecting", the paragraph on when a dimension is complete, beside "The re-check template" | Not blocking. The new text gives a rule the re-check's session must meet: in a confirmed line, a later `reopened` makes the reply not complete, unless it is inside a longer quote or describes a row. The session that writes the line is never told. Its template asks for "its number, confirmed or reopened, the guarding test, and the evidence", names no page, and the dispatch sends nothing else. A line such as "23, confirmed, test_x, nothing reopened" is an honest confirmation, and it makes the whole reply not complete. The one retry gets the same prompt and can fail the same way, and then the re-check stays not complete at that tip. Add a line to the template file and its printed copy, such as "Put the verdict right after the number, and do not use the other word again in that line". The template is under `wslib/`, so that is a machinery change; if it waits, hold it in a defect register row. Verified, read: the paragraph, the printed template and its file, `_verdict`, `_judge_recheck`, and `replied`, which judges a re-check by the same rule. Inferred: that a session writes such a line; the register's closed row on `_judge_recheck` records a reply lost to the other word in a line's evidence, under the older rule. | fixed: the template and its printed copy tell the session to use neither word again in the line |
| 2 | enforcement | "Collecting", the same paragraph | Not blocking. The paragraph now states when a second verdict makes a re-check not complete, and gives it for a confirmed line only. The collector also refuses a reopened line with `confirmed` right beside the verdict, such as "23, reopened and confirmed, test_x". By the page, that line's verdict is the word right after the number, `reopened`, and the reply is complete. A reader who looks here for why such a reply was refused does not find it. Add that a reopened line is refused only when `confirmed` stands right beside the verdict. Verified, read: the paragraph, `_verdict`, whose `BESIDE` pattern returns no verdict there, and two cases of `test_a_re_check_s_verdict_is_the_word_right_after_the_row_number` that hold it. Inferred: what the reader looks for. | fixed: the paragraph says when a reopened line is refused |

## Checked with no finding

- contradiction: the three statements on a declined blocking row of the marked round agree with each other, with step 5 of `docs/code-review.md` and with `refusals`, which asks such a row for its basis and every declined row for its place. "The bullet on declined rows below" names a bullet that exists, and it carries the exception for a security or architecture ticket. Verified, read.
- trigger: the purpose line is unchanged, and the **In short** line's added clause narrows what passes the mark without changing when the playbook runs. Verified, read.
- placement: the forms a decline and a deferral take stay in "The finding lifecycle", and the mark's condition points to its own bullet instead of repeating it. No rule of `docs/procedure-endings.md` is newly restated, and the page is not in the always-loaded layer. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M6`. Verified, read.

Also checked, in the two classes with findings: the decline rule's new sentences match `Held`. A folder counts only when written with a slash, a pinned file counts when the pinned commit holds it and the repository is checked out, and the pin's own folder counts either way. The deferral rule's new clause matches `check` in `wslib/defects.py`, which asks for `--record` when the branch has records and HEAD holds none of their commits. `test_a_file_in_a_pinned_repository_is_a_home_when_the_pinned_commit_holds_it` and `test_a_record_only_off_the_branch_s_history_is_not_a_pass` hold both. Verified, read. Inferred: the tests pass; not run.
