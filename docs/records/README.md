---
kind: reference
last-reviewed: 2026-11-22
---

# Records

What this folder holds: records of work that happened, kept as evidence. For anyone checking what a review, a fix or a run found.

**In short:** one folder or file per record type, each with its shape on a template or a playbook. Every page here other than a README is `kind: record`. A folder is created by the first record written into it.

| Record | Place | Named | Shape |
|---|---|---|---|
| Fix record | `fixes/` | `<YYYY-MM-DD>-<topic>.md`, one per fix | [Fix record template](../templates/fix-record.md) |
| Investigation, audit, retrospective or baseline | `specs/` | `<YYYY-MM-DD>-<variant>-<topic>.md` | [Spec template](../templates/spec.md) |
| Defect register | [defects.md](defects.md) | one file | [Defect register template](../templates/defect-register.md) |
| Lessons log | [lessons.md](lessons.md) | one file | [Lessons log template](../templates/lessons-log.md) |
| Red team review record | `adversarial-reviews/` | as its playbook says | [Red team review, "The record"](../playbooks/red-team-review.md#the-record) |
| Instruction review record | [instruction-reviews/](instruction-reviews/README.md), with its index | as its playbook says | [Instruction review, "The record"](../playbooks/instruction-review.md#the-record) |
| Dispatch record | `reviews/dispatches/<branch>/` | `<tip>-<label>-<attempt>.json`, one per session, written by `python3 ws.py dispatch`, by a review round, and by a person's `python3 ws.py teach-back` | [The round](../playbooks/review-orchestrator.md#the-round) |
| Completion record | `reviews/completions/<branch>/` | `<tip>.json`, one per reviewed commit, written by `python3 ws.py review collect` | [Collecting](../playbooks/review-orchestrator.md#collecting) |
| Findings record | `reviews/findings/<branch>/` | `<tip>.md`, one per reviewed commit, written by `python3 ws.py review collect` | [Collecting](../playbooks/review-orchestrator.md#collecting) |
| Kept handoff note | `handoffs/` | `<YYYY-MM-DD>-<topic>.md`, one per note, written only when the person asks for keep mode | [Handoff, "A kept note"](../playbooks/handoff.md#a-kept-note) |
| Review mark | `reviews/marks/<branch>/` | `<tip>.json`, one per marked commit, written by `python3 ws.py review mark` | [The mark](../playbooks/review-orchestrator.md#the-mark) |
| Teach-back mark | `reviews/marks/<branch>/` | `<tip>-teach-back.json`, one per explained commit, written by a person's `python3 ws.py teach-back` | [Teach-back, "The mark"](../playbooks/teach-back.md#the-mark) |
| Regression run report set | `regression-runs/` | `<YYYY-MM-DD>-<run-id>/`, one folder per run | [Regression run report template](../templates/regression-report.md) |
| Regression candidates ledger | `regression-candidates.md` | one file | [Regression candidates ledger template](../templates/regression-candidates.md) |

Four records live elsewhere. The [question log](../question-log.md) sits at the top of `docs/`, where the contract links it. A design spec and an interview summary sit inside their hand-off plan in `docs/plans/`. A code review of someone else's pull request, or one run by hand, sits in its hand-off plan's "Results", its pull request's description or the report, as step 10 of the [review orchestrator](../playbooks/review-orchestrator.md#steps) says. Every template and record shape is indexed in [templates](../templates/README.md).
