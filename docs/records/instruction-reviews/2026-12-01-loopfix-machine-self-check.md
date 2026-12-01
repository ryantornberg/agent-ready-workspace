---
kind: record
last-reviewed: 2026-12-01
covers: docs/machine-self-check.md
reviewed-at: 81ae391, with the uncommitted change of the m4/loop-fix author
---

# Instruction review: docs/machine-self-check.md

This records the instruction review of the m4/loop-fix change to the machine self-check, for its author and whoever works down it.

**In short:** 2 findings, none blocking: 1 contradiction, 1 step.

## Scope

In scope: the uncommitted diff against 81ae391 to this page, which extends the Pass line of step 6, "Hook replay", with the macOS and Windows suffix of the runner's summary line. The rest of the page was read for lines this change makes stale, step 6's other sentences and the report template among them.

Code read in the worktree at 81ae391: `tests/hook_cases.py` (the module docstring, `BUDGETS`, `SYSTEMS`, `held`, `budget_verdict`, `run`, `missing_events` and `main`). Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/parts.md` ("The hook case runner").

Run on macOS: `python3 tests/hook_cases.py`, exit 0, last line `117 of 117 cases pass; macOS: times are reported, not held to the budget`. Verified. The new suffix matches the code word for word: `main` appends `; <name>: times are reported, not held to the budget` when `held()` is false, with `SYSTEMS` mapping `darwin` to `macOS` and `win32` to `Windows`; `budget_verdict` returns `over` only on Linux. Verified, run on macOS and read for Windows. The page's review date, 2026-11-23, is within the 180 days `page_kinds` allows. Verified, read.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "Steps", step 6 "Hook replay", its Pass and Fail lines | Not blocking. The change says only Linux fails on a time budget, but the Pass line still passes on a last line that reads `<n> of <n> cases pass`, and the Fail line names only failing cases. On Linux a median over its budget fails the run while the last line still reads `<n> of <n> cases pass`: `main` prints the over-budget row as a `FAIL  <row>: median ...` line before the summary, counts only case failures in the summary, and returns 1. An agent following the page reports that run as a pass. The same holds for a `FAIL  no case covers <event>` line. The Pass line needs the exit code 0, or no `FAIL` line, and the Fail line needs the over-budget and uncovered-event lines. Verified, run: with `sys.platform` set to `linux` and every budget set to 0.0001 seconds, `main(["-k", <one before-edit case>])` printed `FAIL  before-edit: median 66 ms is over its 0 ms budget`, then `1 of 1 cases pass`, and returned 1. The uncovered-event line is inferred, read in `main`: `problems` is printed as `FAIL` and left out of the count. | fixed: Pass now needs exit code 0 and no `FAIL` line; Fail names the exit code 1 and each `FAIL` line, a failing case, an over-budget row on Linux or an uncovered event, and says the last line can still read `<n> of <n> cases pass`. Verified, read. |
| 2 | step | "Steps", step 6 "Hook replay" | Not blocking. The page says the replay "takes about a minute". It now runs 117 cases; on this macOS machine it was still running at 120 seconds, when the shell tool moved it to the background, and finished about a minute and a half later. An agent tool whose shell call times out at two minutes, the Claude Code default, may cut the step off and record a fail with no summary line. The step needs the current length and a note to allow a longer timeout or run it in the background. Verified, run: the shell tool's 120-second timeout moved the run to the background, and it then exited 0. The two-minute default of other agent tools is inferred. | fixed: the step now says it takes about three and a half minutes, and that an agent tool that stops a shell command at two minutes should run it in the background or with a longer time limit. Verified, read. |

## Checked with no finding

- trigger: the purpose line, the **In short** line and "When to run it" are unchanged and still fit; the change touches only step 6. Verified, read.
- enforcement: the change adds no must or never; the Rules table is unchanged and each row's `prose` or `eval:fix-a-bug` tag is as before. Verified, read.
- placement: the reason only Linux fails on a budget is stated on `docs/parts.md` under "The hook case runner", and the page gives one clause of it, enough for the agent to read the suffix; it restates no rule from procedure endings. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M5`. Verified, read.
