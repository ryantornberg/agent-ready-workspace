---
kind: record
last-reviewed: 2026-12-09
covers: docs/playbooks/review-orchestrator.md
reviewed-at: 7436f6e, with the uncommitted change of the author of the follow-up to M4 slice L5
---

# Instruction review: docs/playbooks/review-orchestrator.md

This records the instruction review of the review orchestrator as the follow-up to M4 slice L5 changes it, for the author who settles its findings.

**In short:** 3 findings, 1 blocking: 2 contradiction, 1 step.

## Scope

In scope: the diff against 0724164 to this page, in `.dispatch/change.diff`. It changes six places:

- "Collecting": a re-check reply holding any other line with a bar is refused, and an ordered list's number before `row` is markdown.
- "Collecting": the collector refuses, and writes nothing, when a complete tip would be judged not complete.
- "The mark": a new rule on the basis a deferred security or architecture finding, or a deferred blocker from an earlier round, needs.
- "The gate": this repository's CI, an instance's CI, and who handles an engine change.
- "The finding lifecycle": the deferral row's new basis rule, and how `defects check` finds the newest record.
- The re-check template: a new line, "Write no other line with a bar...".

The rest of those sections and the rules table were read for agreement.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/changing-the-machinery.md`, decision 0023, the README's checks table and limits, and `docs/records/defects.md`. Files read: `wslib/templates/review-recheck.txt` at the tip, and `wslib/runner.py` for the options of `defects check`. Code read in the diff: `wslib/collect.py` (`_judge_recheck`, `_in_form`, `_recheck_header`, `collect`, `_was_complete`, `previous`), `wslib/defects.py` (`newest_record`, `check`), `wslib/mark.py` (`deferred_without_basis`, `refusals`), and the new tests in `tests/test_review_collect.py` and `tests/test_finding_lifecycle.py`. The reviewer had no shell and ran no command, test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "The re-check template", against `wslib/templates/review-recheck.txt` | Blocking. The page's printed template gains the line "Write no other line with a bar, such as a note that quotes a command or a table, except a table's header and its separator: one refuses the whole reply." The template file at the tip lacks it, and the diff does not change the file. Its body ends "Give each row its own line, and only one, even when rows share a cause." and then the closing line. So the `dispatch_templates` check fails the commit, since the printed block differs from the file. Until that is fixed, `ws.py dispatch` sends re-check sessions the file without the line, though the collector now refuses a reply that breaks it. The defect register's row on `_judge_recheck` asks for both: refuse such a reply, "and say so in the template". Verified, read: the file and the page. Verified: the session's stop gate ran `python3 ws.py check`, which reported "docs/playbooks/review-orchestrator.md:288: prints the template wslib/templates/review-recheck.txt with a difference at its line 11" `[dispatch_templates]`. | fixed: `wslib/templates/review-recheck.txt` gains the line in the same commit as the page; the reviewer's folder held the template as last committed, at 7436f6e. `dispatch_templates` passes at the commit |
| 2 | contradiction | "Collecting", the re-check paragraph, and the re-check template's new line | Not blocking. The page and the template say any other line with a bar refuses the reply, "but a table's header or separator". The code accepts a narrower header. `_recheck_header` passes only a header with a field that reads `Verdict` and no digit in its first field. The new test lists `\| Row \| State \| Evidence \|` among the lines that refuse a reply. So a reviewer that gives its lines a table header in other words, as the template's wording allows, loses its whole reply. The code also lets through two lines the page does not mention: a line in the form for a row the re-check was not sent, such as `row 2 \| reopened \| ...`, and a line whose bar is escaped as `\|`. Name the header the code accepts, `\| Row \| Verdict \| Evidence \|`, in both places, or widen `_recheck_header`. Verified, read: `_judge_recheck`, `_recheck_header` and `test_any_other_line_with_a_bar_refuses_the_reply` in the diff. | fixed: the page and the template now name the header the code accepts, one with a Verdict column, and the page says that a line in the form for a row not sent, and an escaped bar, do not refuse the reply |
| 3 | step | "The finding lifecycle", the row "A deferral names an open row of the defect register" | Not blocking. The new sentences "It finds the newest record as [collecting] finds the one a round carries ... When a record is left that the newest does not carry ... it asks for `--record`" follow a sentence whose last subject is `python3 ws.py review mark`. Only `defects check` finds the newest record this way, through `newest_record`, and only it takes `--record`. `review mark` reads the findings record that names the reviewed commit, and has no such option. Name `python3 ws.py defects check` as the subject instead of "It". Verified, read: `wslib/defects.py` in the diff, and `--record` defined only on `defects_check` in `wslib/runner.py`. | fixed: the sentences now name `defects check` as their subject |

## Checked with no finding

- contradiction, beside findings 1 and 2: the new paragraph on collecting a complete tip again matches `collect`, which raises before it writes when `_was_complete` holds and the new reading lists what is missing. The deferral basis rule in "The mark" and the lifecycle matches `deferred_without_basis`. The register row's quoted Where cell is not taken as a ticket's quote, and a blocker counts as earlier when the marked round did not report it. "The gate" agrees with changing the machinery's step 6 and with `kit/seed/ci.yml`. Verified, read.
- trigger: the purpose line and the **In short** line are unchanged. The **In short** line still sends the author to the finding lifecycle for each disposition, so the new deferral rule is reached from it. Verified, read.
- enforcement: the deferral basis is held by `test_the_mark_refuses_a_deferred_security_finding_with_no_basis` and `test_the_mark_refuses_an_earlier_round_s_blocker_deferred_with_no_basis`. The collector's refusal is held by `test_collecting_a_complete_tip_again_as_not_complete_writes_nothing`. The reply rule is held by `test_any_other_line_with_a_bar_refuses_the_reply`. The template's wording is held by the `dispatch_templates` check, which is why finding 1 fails the commit. Verified, read.
- placement: "The gate" states the engine rule in a clause and links changing the machinery. The lifecycle links "Collecting" for the record search, and does not restate it. Verified, read.
- eval-case: the page is marked `proof: unproven`, `prove-by: M6`. Verified, read.

## Re-check

A fresh session at the worker tier re-checked the page on 2026-12-09. It worked in a folder at d142b39 that holds the pages as the author left them, with the change, `git diff 0724164` with the pages, in `.dispatch/change.diff`. Read: "Collecting", "The mark", "The gate", "The finding lifecycle" and the re-check template on the page; `wslib/templates/review-recheck.txt` in the folder; `wslib/collect.py` (`_judge_recheck`, `_in_form`, `_recheck_header`, `collect`, `_was_complete`), `wslib/defects.py` (`newest_record`, `check`) and `wslib/mark.py` (`deferred_without_basis`, `refusals`) in the diff. The session had no shell, so nothing was run.

| # | Verdict | Evidence |
|---|---|---|
| 1 | Settled. | `wslib/templates/review-recheck.txt` now holds, at its line 21, "Write no other line with a bar, such as a note that quotes a command or a table, except a table's header with a Verdict column, and its separator: one refuses the whole reply.", the same text the page prints at its line 288, so the printed block and the file agree and `ws.py dispatch` sends the line. Verified, read: both files. Inferred: that `dispatch_templates` passes, since no check was run here. |
| 2 | Settled. | "Collecting" now names the header the code accepts, one "which has a field that reads `Verdict` and no digit in its first, such as `\| Row \| Verdict \| Evidence \|`", and the template says "a table's header with a Verdict column". That matches `_recheck_header`. The page also says "A line in the form for a row the re-check was not sent, and a bar written as `\|`, do not refuse it", which matches `_judge_recheck`: a line with no unescaped bar is skipped, and one whose number is not sent passes when `_in_form` holds. Verified, read. |
| 3 | Settled. | The lifecycle row now reads "`defects check` finds the newest record as [collecting] finds the one a round carries ... it asks for `--record`", with `defects check` as the subject. That matches `newest_record`, which calls `collect.previous` with `at_tip=True` and raises an error naming `--record`. Verified, read. |

What a fix broke:

- Nothing. The new template line and the "Collecting" paragraph name the same header rule, and the lifecycle row's deferral basis agrees with "The mark", which already says a blocker first reported in the marked round passes only when declined. Verified, read.

What the first reading missed:

- Not blocking, step. "Collecting" says "collect each round before you merge a main that changed a template, and do not collect an earlier tip again after such a merge." A template can also change on the branch itself, as this change edits `review-recheck.txt`. A round dispatched before that commit and not yet collected then holds prompts that no longer match the working copy's template, so its tip, not yet complete, is rewritten as not complete, as the same paragraph says. The page names a merge of main as the only way this happens. Say "before you commit or merge a change to a template". Verified, read: the paragraph and `collect`. Inferred: that a branch would dispatch a round, then change a template, before collecting.

Author's dispositions after the re-check, 2026-12-09: fixed, "Collecting" now says to collect each round before you commit or merge a change to a template. No further re-check.
