---
kind: reference
last-reviewed: 2026-12-09
---

# Code review

What an agent's code review checks, and how to act on what it finds. For a person whose change is reviewed, or who asks for a review.

**In short:** several fresh agent sessions each review one side of a change, such as security or its tests, and their findings land in one table. Each finding is an obvious fix or a decision, with a severity. The [review orchestrator](playbooks/review-orchestrator.md) holds the steps, and `python3 ws.py review round` and `review collect` run them. A clean review is marked, and in this repository a pull request that changes a machinery path, such as the scripts, checks, hooks, tests, CI or the manifest, or the code under `src/`, opens only with that mark.

## What runs

The agent first builds and lints the change at its tip and at the commit it started from, and compares the two. On your own branch, a new error or a new warning stops the review until it is fixed, as the [definition of done](definition-of-done.md) counts them. On someone else's pull request, it becomes a finding.

Then each side of the change goes to its own fresh session, which sees the change and the request, never the author's reasoning. Five sides are always reviewed: code, architecture, security, test adequacy and reuse. Others are added when the change calls for them, such as accessibility for a screen in `src/orders-web`. Reuse and docs drift are advisory. [The dimensions](playbooks/review-orchestrator.md#the-dimensions) lists each one and when it runs.

The agent that runs the review collects the findings. It never fixes or settles them, and posts nothing without your yes.

## The two labels on a finding

Every finding has a kind and a severity, as [the playbook](playbooks/review-orchestrator.md#the-two-labels-on-a-finding) defines them:

| Label | Values | What it tells you |
|---|---|---|
| Kind | Obvious fix, or decision | Whether there is one right answer to apply, or a choice someone must make. |
| Severity | Blocker, should-fix, or nit | How much it matters, apart from its kind. |

The reviewer sets the kind. You may raise an obvious fix to a decision when you disagree with the reviewer's answer. You never lower a decision to an obvious fix.

## On your own branch

1. Ask the agent to review the branch before its pull request opens, and again before each later push. In this repository, a pull request that changes a machinery path, such as the scripts, checks, hooks, tests, CI or the manifest, or the code under `src/`, opens only after a review of its pushed branch has been marked, on the [fix a bug](playbooks/fix-a-bug.md) path too: the guard refuses it otherwise. A pull request of pages alone needs no review mark.
2. Read the report. Decisions above a nit come first, then every security and architecture finding above a nit, then at most five nits of any kind, a decision among them, and a count of the rest, then the counts. The record keeps every finding.
3. Settle each finding: fix it, defer it to an open row of the [defect register](records/defects.md), or decline it with a reason a stranger could judge. The agent writes your answer in the record's Disposition column, as [the finding lifecycle](playbooks/review-orchestrator.md#the-finding-lifecycle) says: a fix names the test or check that fails without it, a decline names where the defect now lives, which is the file that holds it or a register row, or for a security or architecture finding its ticket, with a quote from it or a comment id, and a deferral quotes the register row's Where cell whole. A deferred security or architecture finding, or a deferred blocker, also shows the basis a decline of it needs: its ticket with a quote or a comment id, or your initials and the date. The quote of the register row is not that basis.
4. Ask for a review again. Whether the next round reads the whole branch or just what changed, and how it checks each fix, is in the [review orchestrator's steps](playbooks/review-orchestrator.md#steps).
5. When a round leaves no blocking finding open, the agent marks the reviewed commit with `python3 ws.py review mark`. A blocking finding the marked round itself reported passes only when you decline it with a ticket key and a quote from the ticket or a comment id, or with your initials and the date, and the decline names where the defect now lives, as step 3 says; left open or deferred, it stops the mark. A blocker an earlier round reported may also be deferred, and declined or deferred it needs the same basis. The mark is a file that records that the review ran on that exact content. It refuses while a blocker is open, a finding row was changed or removed, a declined or deferred security or architecture finding, or a declined or deferred blocker, has no ticket or signed-off acceptance behind it, a fix names no check, a decline names no place where the defect now lives, or a deferral names no open register row. The mark is not signed: it shows that a review ran, not who ran it, nor who wrote an acceptance. See [the mark](playbooks/review-orchestrator.md#the-mark).

Opening, publishing and merging the pull request follow [the contract's rules](../AGENTS.md#rules); in this repository the gate also needs this review's mark, as step 1 says.

## On someone else's pull request

1. Ask the agent to review the pull request by its number. For a full review, it reads the pull request in a separate folder, as [review in a worktree](review-in-a-worktree.md) says, so your own working copy does not change. A review of one dimension alone, such as architecture, reads files at the tip with `git show TIP:PATH` and makes no folder.
2. The agent checks each finding again against the code and its history, matches it with the threads already open, and drafts one overview comment.
3. Read the draft. Nothing is posted without your yes, and it posts under your own sign-in. Say no, or ask for changes, as you would for your own comment.

## When you receive a review

Each comment opens with what goes wrong for a user or caller, then the detail, then a line saying `Suggested fix:` or `Decision needed:`.

To work through the comments with an agent, one at a time, use the [feedback walk-through](playbooks/feedback-walkthrough.md).

To answer a comment yourself:

| You | Reply with |
|---|---|
| Fixed it | The commit that fixes it, once that commit is pushed. |
| Disagree | Your reason, one a stranger could judge. |
| Were asked to decide | The decision, or the name of the person who decides. |
| Do not understand it | A question in the same thread. |

## What is planned

| Planned | Milestone |
|---|---|
| Line comments on a pull request, and reading the request from a tracker | M8 |

## Rules

| Rule | Enforced by |
|---|---|
| Each reviewer sees the change and the request, never the author's reasoning. | `prose` |
| The agent that runs the review never fixes or settles a finding. | `prose` |
| Nothing is posted on a pull request without the person's yes. | `prose` |
| In this repository, a pull request that changes a machinery path or code under `src/` opens only with a review mark on its pushed branch. | `review_gate#gh pr create --draft on machinery with no mark is refused, naming the mark` |
| The reviewer sets a finding's kind; the author may raise it to a decision and never lowers it. | `prose` |
| A declined finding carries a reason a stranger could judge. | `prose` |
