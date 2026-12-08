---
kind: reference
last-reviewed: 2026-11-22
---

# Templates

Every shape this workspace asks you to copy: the templates in this folder, and the record shapes another page defines. For anyone about to write a plan, a record or a standard text.

**In short:** find the row for what you are writing, open its page and copy its skeleton. The page holds the shape and its rules; the row says when to use it and where your copy goes.

## Templates in this folder

| Template | Use it when | Your copy goes |
|---|---|---|
| [Hand-off plan](hand-off-plan.md) | Work fails the [size gate](../size-the-work.md#the-gate) and needs a plan a person approves. | `docs/plans/<name>.md`, or inside an epic folder |
| [Spec](spec.md) | The design spec of a plan, or a standalone investigation, audit, retrospective or baseline. | The design spec: inside the plan. The other four: `docs/records/specs/<YYYY-MM-DD>-<variant>-<topic>.md` |
| [Epic folder](epic-folder.md) | Work needs three or more plans or specs, or is an epic in the tracker. | `docs/plans/<epic-slug>/`, with `README.md` as its hub |
| [Decision record](decision-record.md) | A decision meets the three conditions in [when a decision gets a record](../playbooks/decision-interview.md#when-a-decision-gets-a-record) and the person says yes, or an approved plan asks for a record. | `docs/decisions/<NNNN>-<topic>.md`, with the next free number |
| [Milestone record](milestone-record.md) | A milestone's slices are finishing and it needs its sign-off record. | `docs/milestones/m<n>.md` |
| [Project hub](hub.md) | A project, one or more repositories that ship together, has more than one documentable unit, or a unit easy to mistake for another. | `docs/projects/<project>/README.md`, with its unit pages beside it, until an instance settles the [open question on where per-repository docs live](../adopt-the-workspace.md#open-question-where-per-repository-reference-docs-live) |
| [Unit doc](unit-doc.md) | A service, library, client or piece of infrastructure needs its reference page. | Not settled: the same open question |
| [Bug ticket](bug-ticket.md) | You file or rewrite a bug in the tracker. | The tracker, as an outward write |
| [Pull request](pull-request.md) | You open a pull request, or do the bookkeeping after one merges. | The pull request's description, as an outward write |
| [Fix record](fix-record.md) | You start a fix on the [fix a bug](../playbooks/fix-a-bug.md) path. A slice of a hand-off plan reports in the plan instead. | `docs/records/fixes/<YYYY-MM-DD>-<topic>.md`, one per fix |
| [Defect register](defect-register.md) | You find a defect in passing that you are not fixing now, or defer a review finding on your own change. | One file, [docs/records/defects.md](../records/defects.md) |
| [Lessons log](lessons-log.md) | A mistake led you to change what prevents it, such as a rule, a check or a template. | One file, [docs/records/lessons.md](../records/lessons.md) |
| [Fresh-session prompt](fresh-session-prompt.md) | A person asks for a prompt to start a new session on a task, or a task needs a context of its own, such as one slice of a plan. | Not saved: your reply, in one fenced block |

An outward write, such as a ticket or a pull request description, follows [procedure endings](../procedure-endings.md#outward-writes).

## Lane templates

These serve one lane of work, named in each page's `lane` key. Each is a draft that no real work has used yet; the milestone in the last column uses it first. [Reading paths by role](../reading-paths.md) lists each lane's pages in reading order. A new lane template adds its row here and a line in its role's path there, in the same commit.

| Template | Lane | Use it when | Your copy goes | First used in |
|---|---|---|---|---|
| [Regression case](regression-case.md) | QA | You write or fix one case of a regression suite. | The instance's suite, by default `regression/cases/<area>/<case-id>.md` | M10 |
| [Regression run report](regression-report.md) | QA | A [regression run](../playbooks/regression-run.md) writes its report set. | `docs/records/regression-runs/<YYYY-MM-DD>-<run-id>/`, three files | M10 |
| [Regression candidates ledger](regression-candidates.md) | QA | A bug is proposed as a new regression case. | One file, `docs/records/regression-candidates.md` | M10 |
| [QA test plan](qa-test-plan.md) | QA | You hand QA a release or a change to test. | The tracker's QA sub-task, as an outward write | M6 |
| [Standup log](standup-log.md) | Product | A [standup report](../playbooks/standup-report.md) saves its entry. | One file outside every repository, as the page says | M9 |
| [Epic satellites](epic-satellites.md) | Product | An epic needs questions for other teams, a tracker map or an unattended-run plan. | As the page says: the first two as sections of the [epic folder](epic-folder.md)'s hub, the run plan as a plan beside it | M9 |

## Record shapes another page defines

These have no page here. The page that holds or writes them defines the shape, so open it there.

| Record | Use it when | Shape | Your copy goes |
|---|---|---|---|
| Interview summary | A decision interview ends. | [Decision interview, "The summary"](../playbooks/decision-interview.md#the-summary) | Inside the draft hand-off plan, as that section says |
| Red team review record | A fresh session attacks a finished hand-off plan, a requirements document, or a milestone before its sign-off. | [Red team review, "The record"](../playbooks/red-team-review.md#the-record) | `docs/records/adversarial-reviews/`, named as that playbook says |
| Handoff note | A session stops mid-task and a later one carries on. | [Handoff, "The note"](../playbooks/handoff.md#the-note) | Outside every repository; in keep mode, `docs/records/handoffs/`: see [two modes](../playbooks/handoff.md#two-modes). |
| Review record | A change is reviewed by the review orchestrator by hand, as on someone else's pull request. | [Review orchestrator](../playbooks/review-orchestrator.md#steps), step 10 | As step 10 says: the hand-off plan's Results when the work has one, else the pull request's description, or your report |
| Findings record | `python3 ws.py review collect` collects a review on your own branch; it writes the record. | [Review orchestrator, "Collecting"](../playbooks/review-orchestrator.md#collecting), and step 10's form | `docs/records/reviews/findings/<branch>/<tip>.md`, committed on the branch, linked from the plan's Results when there is one |
| Completion record | The same collect writes it beside the findings record. | [Review orchestrator, "Collecting"](../playbooks/review-orchestrator.md#collecting) | `docs/records/reviews/completions/<branch>/<tip>.json`, committed on the branch |
| Instruction review record | A guidance page is added or changed. | [Instruction review, "The record"](../playbooks/instruction-review.md#the-record) | `docs/records/instruction-reviews/`, with a row in [its index](../records/instruction-reviews/README.md) |
| Question-log row | You had to ask a person something the workspace should have answered. | [Question log](../question-log.md): its table, and its kinds of gap | A row in [docs/question-log.md](../question-log.md), as [procedure endings](../procedure-endings.md#the-question-log-entry) says |
| Kickoff prompt | A newcomer starts a first real task. | [Question log, "The kickoff prompt"](../question-log.md#the-kickoff-prompt) | Not saved: pasted into a new session, with the task filled in |

Every records folder is listed in [records](../records/README.md).
