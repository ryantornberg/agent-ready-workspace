---
kind: decision
status: accepted
date: 2026-12-07
deciders: the maintainer, through M4's approved plan, slice L5; the slice's builder for what the plan left open, named below
last-reviewed: 2026-12-07
---

# 0024: A person explains a change from their own terminal, a fresh session grades it, and the mark sits beside the review mark

**In short:** `python3 ws.py teach-back` is a person's command. It takes their explanation at the terminal, has fresh sessions grade it, and writes a `passed` mark only from those sessions' transcripts. A small change gets one question, or a skip with its reason. The mark lives in the review mark's store, under the same guards, and counts at later commits by the same rule.

## Context

An agent can write a plan or a change faster than its owner can understand it. The review mark of [decision 0021](0021-the-review-mark.md) shows that fresh sessions read a change. It says nothing about the person who approves or publishes it.

M4's plan, `docs/plans/m4-fail-closed-guards-review-loop-and-evals.md`, settles the method in slice L5: the person explains, a fresh grader grades, and a mark records it. The plan's red team found two ways it could fail. Nothing tied the words to the person. And a grader that asked a follow-up could never give a pass, since a dispatched session takes one turn only.

## Decision

From the plan:

- **The words never pass through an agent.** The command takes them at the person's terminal. The `person_only` hook refuses an agent's run. The command refuses itself when an agent tool's marker variable is set, or standard input is not a terminal.
- **Follow-ups go to a second session.** It gets the explanation, the first session's questions and the person's answers. So each session still holds one prompt, and is bound to its dispatch record as a reviewer's is.
- **The mark sits beside the review mark,** and records `passed` or `skipped` at the commit. A commit that changes only record paths keeps it.
- **It scales to size.** A change that passes the size gate gets one question, or a recorded skip.

The builder chose the rest:

- **The tool decides the pass, not the grader.** The grader grades each decision `covered`, `missed` or `wrong`, and asks one question for each gap, numbered by its row. `wslib/teachback.py` passes a reply with no gap. A reply whose questions and gaps do not match is not counted, and gets one retry.
- **The mark's file is `<commit>-teach-back.json` in the review mark's own folder.** The guards already refuse an agent's write there, so no guard's rule changed. One commit holds one mark, so the command never writes over a pass: the next run waits until that mark is committed. After that, a plan may always be explained, also the same one again, since it may have been revised. With no plan, a change that reads `passed` is not graded again.
- **A reader can check a mark with no transcript.** It reads the dispatch records the mark names, from the same commit, and grades their replies again. Each record must sit where the dispatch keeps it, and each commit id must be one, before git or a file is read by it. `read` in `wslib/teachback.py` gives the answer for a head. The merge policy's gate asks it before `ws.py ready` publishes in a `person` repository, as [decision 0023](0023-the-merge-policy.md) says.
- **A person may try again at the same commit.** A review dimension gets one session at a commit, so that nobody shops for a kinder reviewer. A teach-back is there for the person to learn, so each try gets new sessions. Every try leaves its records, so the count shows.
- **A skip has no grader behind it.** It is the person's word, and it never reads as `passed`. A plan cannot be skipped, since a change with a plan failed the size gate.

## What it gave up

- **It does not prove who typed.** A person can paste an agent's words. An interpreter, or a line built to look like a terminal, gets past the person check, as the README's limits say of every person-only command.
- **The person's words are committed.** In a public repository, anyone can read them. The command says so before it asks.
- **A plan may change after its teach-back.** Plans are record paths, so the mark stays when the plan is edited. Binding it to the plan's text would end the mark at the approval line that follows it.
- **A pass on one plan stands for the whole head.** A branch may hold another plan that nobody explained, and the head still reads `passed`. A check for each plan would have to tell a new plan from an edit to an old one, and approving a plan is a separate step.
- **The default branch must be called `main`.** The command takes the change from `origin/main`, or the clone's own `main`. With neither, it stops and writes no mark. In a `person` repository with no `main`, a person publishes on GitHub.
- **It covers the workspace's own repository only.** A pull request in a repository pinned under `src/` has no teach-back of its own; the plan behind it can.
- **The tool does not judge size.** The person says whether the change passes the gate.
- **A marked commit must keep its id.** A rebase or a cherry-pick gives a commit a new id, and main would then hold a mark of a commit it does not have. So a plan's commit on main is pushed before its teach-back, a branch whose plan holds a mark merges main rather than rebasing, and an agent never moves a marked commit: teach-back's step 6 and procedure endings' "When main has moved" say how. The person may still rebase one; they then run the teach-back again at the new commit, and the old mark stays as the record of the commit that is gone. Amended 2026-12-09 by the follow-up to M4 slice L5.
- **It costs one or two driver-tier sessions a try.** They count toward a milestone's review sessions, not toward a pull request's cap.

## Options rejected

- **The explanation read from a file.** An agent could have written the file.
- **One session that asks and then grades.** It would need a second turn, and a session with a second turn does not count.
- **The agent that made the change grades it.** It knows its own reasoning, and would fill the person's gaps with it.
- **A store of its own.** It would need its own pattern in two guards, for the same protection.
- **A quiz with fixed questions.** It tests recall of the questions, and shows nothing about the decisions nobody thought to ask about.
