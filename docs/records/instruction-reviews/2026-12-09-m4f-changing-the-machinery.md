---
kind: record
last-reviewed: 2026-12-09
covers: docs/changing-the-machinery.md
reviewed-at: 7436f6e, with the uncommitted change of the author of the follow-up to M4 slice L5
---

# Instruction review: docs/changing-the-machinery.md

This records the instruction review of changing the machinery as the follow-up to M4 slice L5 changes it, for the author who settles its findings.

**In short:** 2 findings, none blocking: 1 step, 1 enforcement.

## Scope

In scope: the diff against 0724164 to this page, in `.dispatch/change.diff`, under "The path for a machinery change". Step 5 now limits its account of CI to this repository and says what an instance's CI, `kit/seed/ci.yml`, does. Step 6 says who handles a pull request that changes the engine, `ws.py` or `wslib/`: a person publishes it, and an agent may merge it only from a working copy on main (Q155). The rest of the section, the paragraph on `python3 ws.py merge NUMBER`, and the rules table were read for agreement.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/decisions/0023-the-merge-policy.md`, `docs/playbooks/git-host-operations.md`, `docs/playbooks/review-orchestrator.md` ("The gate"), `docs/procedure-endings.md`, the README's limits on the engine that runs the gate, `docs/records/defects.md`, and the plan's "Changes after approval" entry for Q155. Files read: `kit/seed/ci.yml`. The reviewer had no shell and ran no command, test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "The path for a machinery change", step 6 | Not blocking. The new rule lets an agent merge an engine change "only from a working copy on main", but does not say what counts as one. Its purpose is that main's own code runs the merge, so the merge needs main as `origin/main` holds it. A local `main` that is behind, or that holds unpushed commits, runs other code. The paragraph below step 6 says `ws.py merge` works from a worktree while another session holds the main copy. In that case git does not let a second worktree check out `main`, and the page gives no default, such as a detached worktree at `origin/main` after `git fetch origin`. An agent cannot tell whether that counts, or whether it must wait for the main copy. Inferred, from the rule's stated purpose and git's refusal to check out one branch in two worktrees; not run. | fixed: step 6 now says what counts, `main` or a detached HEAD at `origin/main`'s commit after `git fetch origin`, such as a detached worktree of `origin/main` while another session holds the main copy |
| 2 | enforcement | "Rules", the rows on `ws.py ready` and `ws.py merge` | Not blocking. Step 6 adds two rules: a person publishes a pull request that changes the engine, and an agent merges one only from a working copy on main. It says no command refuses either one. The rules table has no row for them, not even `prose`. The row "An agent publishes with `python3 ws.py ready NUMBER`" names one exception only, a range that changes `.github/workflows/`. So the table, and `python3 ws.py rules`, which reads it, show an agent that it may publish an engine change. Verified, read: the table and step 6. Inferred: that `ws.py rules` lists the table's rows, from the index's entry "Which rules a check enforces". | fixed: a rules row, tagged `prose`, names both rules for an engine change and says no command refuses it |

## Checked with no finding

- contradiction: step 5's account of an instance's CI matches `kit/seed/ci.yml`. It runs on `pull_request`, a push to `main` and a weekly schedule, on three systems, with no review gate step. Step 6's engine rule agrees with the README's limits ("merged by a person who has read it, or from a working copy on main"), with decision 0023's new amendment, with the review orchestrator's "The gate" and with git-host operations. Step 6 labels the rule an exception to the merge policy's `agent`, as the contract's rule on merging needs. Verified, read.
- trigger: the purpose line, the **In short** line and the headings are unchanged. Verified, read.
- placement: the engine rule's full text sits here, and the other pages link here for it. The reason "about the merge alone" is said once. Verified, read.
- eval-case: the page is marked `proof: unproven`, `prove-by: M4`. Verified, read.

## Re-check

A fresh session at the worker tier re-checked the page on 2026-12-09. It worked in a folder at d142b39 that holds the pages as the author left them, with the change, `git diff 0724164` with the pages, in `.dispatch/change.diff`. Read: the page's "The path for a machinery change" and its rules table; the README's limits on the engine that runs the gate; decision 0023's `agent` bullet; git-host operations' paragraph on this repository's pull requests and its "Publish and merge" row; the review orchestrator's "The gate"; `AGENTS.md`. The session had no shell, so nothing was run.

| # | Verdict | Evidence |
|---|---|---|
| 1 | Settled. | Step 6 now says what counts as a working copy on main: "`main` or a detached HEAD at `origin/main`'s commit, after `git fetch origin`, such as a detached worktree of `origin/main` under `.claude/worktrees/` while another session holds the main working copy". That is the default the finding asked for in the case where git refuses a second checkout of `main`, and it matches the contract's rule on working in a worktree only while another session holds the main copy. Verified, read. A small gap is left; see what a fix broke. |
| 2 | Settled. | The rules table has a new row: "A pull request that changes the engine, `ws.py` or `wslib/`, is published by a person, and an agent merges it only from a working copy on main, as step 6 says. Neither command refuses it." tagged `prose`. It sits beside the `ws.py ready` row, so the table no longer shows an engine change as an agent's to publish. Verified, read. |

What a fix broke:

- Not blocking, step. Finding 1's fix ties a detached HEAD to `origin/main`'s commit but not a local `main`: "`main` or a detached HEAD at `origin/main`'s commit". Read literally, a local `main` that is behind `origin/main`, or that holds unpushed commits, counts, which is the case finding 1 named. A `main` behind still runs main's code, not the branch's, so the stated purpose holds; one with unpushed commits runs code no review read. Say "`main` or a detached HEAD, either at `origin/main`'s commit". Verified, read. Inferred: that an agent reads the qualifier as applying to the detached HEAD alone.

What the first reading missed:

- Nothing new in the scope. The README's limits, decision 0023, git-host operations and the review orchestrator's "The gate" all state the engine rule as step 6 does, and step 5's account of an instance's CI matches what the first reading checked. Verified, read.

Author's dispositions after the re-check, 2026-12-09: fixed, step 6 now says "`main` or a detached HEAD, either at `origin/main`'s commit". No further re-check.
