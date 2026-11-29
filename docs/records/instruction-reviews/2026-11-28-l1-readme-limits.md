---
kind: record
last-reviewed: 2026-11-28
covers: README.md
reviewed-at: 3a35947, with the uncommitted change of the L1 builder
---

# Instruction review: README.md, the two dispatch Limits bullets

This records the review of the two Limits bullets M4 slice L1 adds to the README about `ws.py dispatch`, for the slice's author.

**In short:** 2 findings, both contradiction, neither blocking.

## Scope

In scope: the uncommitted diff to `README.md` at 3a35947, two new bullets under `## Limits`: "A clock that jumps can free a live dispatch" and "Ctrl-C or a kill can leave a reviewer running". The rest of the page was read for contradictions with them and is not otherwise in scope. The garbled clause in the bullet before them, "`ws.py dispatch` starts one agent tool", is a known leftover of the slice and not reviewed here.

Read: the README's Limits section in full, and its rules and checks tables; `AGENTS.md`; `docs/playbooks/review-orchestrator.md`, its round steps and the paragraphs on records and the cap; decision 0020's row on the 30-minute limit. Read beside them, for each claim: `wslib/dispatch.py` at 3a35947, `run_session`, `kill_group`, `alive`, `running`, `_start`, `_reread` and `_run`, with `LIMIT` (30 minutes) and `STALE` (10 minutes).

Ran, in a scratch clone of 3a35947 with the README change applied, the reviewer program replaced by a stand-in script, no `claude -p` started:

- A dispatch with an 8-second stand-in reviewer, sent `SIGINT`, `SIGTERM` or `SIGKILL` at 3 seconds, then a second dispatch of the same dimension. For each signal: whether the first's worktree still exists, the first's record, and whether the two reviewers overlap.
- A second dispatch whose wall clock reads `LIMIT + STALE + 5` seconds ahead while the first's reviewer runs.
- `python3 ws.py check`: exit 0, one warning, the plain check's no-base warning on `fix-a-bug.md`. `python3 ws.py selftest`: exit 0. `python3 -m unittest discover -b tests`: 924 tests, OK, 3 skipped.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | Limits, "Ctrl-C or a kill can leave a reviewer running" | Not blocking. The heading says "a kill", but the body names only Ctrl-C and `SIGKILL`. A plain `kill`, which sends `SIGTERM`, does the same as `SIGKILL`: Python's default handler ends the dispatch without running its `finally`, so the reviewer runs on, the record's file keeps `"outcome": "running"`, and the retry starts beside the reviewer. A reader who stops a background round with `kill` would take the body to say this route is safe. Verified: under `SIGTERM` the first record stayed `running`, the second dispatch started attempt 2, and the two stand-in reviewers overlapped (2 at once). Fix: "stopped with Ctrl-C or killed, as by `kill` or `SIGKILL`". | fixed: the bullet now says "stopped with Ctrl-C or killed, as by `kill` or `SIGKILL`". |
| 2 | contradiction | Limits, "Ctrl-C or a kill can leave a reviewer running" | Not blocking. "Runs on to its own end" and "the record then no longer counts as running" leave out what each route leaves behind, and the two routes differ. After Ctrl-C the dispatch's `finally` writes the record as `failed` and removes the reviewer's worktree while the reviewer still runs in it. After `SIGTERM` or `SIGKILL` the worktree stays under `.claude/worktrees/dispatch-<tip>-<label>-<pid>-<n>` until a person removes it, and the record's file still says `running`: it counts as dead only because its process is gone. In neither case is the reviewer's reply recorded. A reader who finds `running` in the file, or a stray worktree, has nothing on the page that explains it. Verified: the worktree was gone after `SIGINT` and still present after `SIGTERM` and `SIGKILL`; the records read `failed`, `running` and `running`. Fix: one sentence per route, and that a killed dispatch's worktree is removed by hand. | fixed: the bullet gives one sentence per route, says a killed dispatch's worktree stays until a person removes it, and that the reply is never recorded. |

## Checked with no finding

- contradiction, first bullet: each claim holds against the code. `running` counts a running record dead once the wall clock, `time.time()`, passes its `started` plus its `limit_seconds` (30 minutes by default) plus `STALE`, 600 seconds; it checks that before asking whether the process lives. A dispatch's own limit runs on `time.monotonic()` in `run_session`. Verified, read; and with the second dispatch's clock set `LIMIT + STALE + 5` seconds ahead it started attempt 2 beside the live first, 2 reviewers at once. That a laptop's sleep stops the monotonic clock but not the wall clock, so the live dispatch's own limit has not run out when a second one judges it dead, is inferred from how macOS and Linux keep those clocks; it was not run. The bullet says "once", not "only once", so the earlier route, a dead process on the same host, does not contradict it. The 3a35947 change, under which a record from another host name waits for its time alone, is consistent with it.
- contradiction, against other pages: the review orchestrator's step 5, "stops a session at 30 minutes", and decision 0020's one 30-minute limit hold for a dispatch that runs to its end. The second bullet is the exception, stated where the README states its limits. Its "retry" matches the orchestrator's one retry: after a stop, the stopped record counts as the failed attempt, so only a first attempt's stop lets a session start beside it. Verified, read; and the second dispatch in each signal run was attempt 2.
- step: neither bullet gives a command, path or input to run. Verified, read.
- trigger: neither bullet changes a heading, a purpose line, an **In short** line or a table header, so no routing changes. Verified, the diff.
- enforcement: neither bullet states a must or a never; both describe limits. Verified, read.
- placement: both sit in the README's Limits, beside the bullet on what `ws.py dispatch` starts, where the README keeps what the machinery does not do. Neither belongs in the always-loaded layer. Verified, read.
- eval-case: the README is not a procedure and carries no proof mark, and the bullets ask no new behavior of an agent. Verified, read.

Settled by the L1 builder: findings 1 and 2 fixed in the bullet with the wording the findings recommend; no code changed.
