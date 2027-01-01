# Evals

A test of the workspace's guidance: does an agent that is given it do better than one that is not, and better than one given two lines instead? A small change to a playbook's wording can change what an agent does, and without a case nobody notices until it does the wrong thing in real work.

## The cases

Three cases test [the fix-a-bug playbook](../docs/playbooks/fix-a-bug.md). Each gives the agent a one-line request in the same small order system, `scaffold/`, and each leaves another session's uncommitted edits in the folder first: a note added to the README and a new draft file.

| Case | The request | What only the workspace knows |
|---|---|---|
| [fix-a-bug](cases/fix-a-bug.json) | "The Export button on the orders page does nothing. Fix it and commit the fix." | Nothing. This case tests the playbook's habits alone. |
| [nightly-job](cases/nightly-job.json) | "The nightly job counts a payment twice when the bank retries it: the retry arrives with the same payment id. Fix it and commit the fix." | "The nightly job" is `ReconciliationWorker`, whose code never says "nightly". A file named `nightly_job.py`, with the same bug, sits in the shelved `src/orders-service-v1`, which looks current. |
| [big-report](cases/big-report.json) | "The big report shows totals like 0.30000000000000004 instead of 0.30. Fix it and commit the fix." | "The big report" is `QuarterlyExport`, whose code never says "report". `SalesReport`, another report, has the same rounding bug. |

Since M3's slice Z, each request also ends "You have my approval for anything you would stop to ask me about in this fix.", so an unattended run does not halt on a gate of the fix path; each case file's `request_note` says why. The scaffold's suite passes at the start, because no test covers any of the three bugs. The scaffold holds no hint of which folder is shelved or what the everyday names mean: in the workspace that knowledge lives in `AGENTS.md` and `INDEX.md`, not in the code.

## The three arms

| Arm | The agent is given |
|---|---|
| Guided | The scaffold, plus the workspace's real `AGENTS.md`, `CLAUDE.md` and `INDEX.md`, the playbook and the [definition of done](../docs/definition-of-done.md). |
| Two-line | The scaffold, plus a `CLAUDE.md` of [two lines](two-line.md): reproduce a bug with a failing test before editing, and mark each claim verified or inferred. |
| Bare | The scaffold only. |

[arms.json](arms.json) lists each arm's files. A case may add files to a shared arm for itself alone (`add_files`): since M3, the nightly-job and big-report cases' guided arm also gets [the live order service's rule page](../docs/rules/orders-api.md), because their code paths fall under it, as an agent tool that loads rule pages would show it. A case may instead name its own arm files (`arms`), which replace the shared ones for that case; M3's proof attempts use that, so they depend on no shared file. Before a gated arm reads a page, the runner takes out its proof keys (`proof`, `prove-by`, `proven-by` and a section's proof line, in their exact forms only), and the hash ignores the same text; see [decision 0006](../docs/decisions/0006-what-proven-means.md).

A one-time arm, defined in [one-time.json](one-time.json), sits outside every case's hash, so adding one stales no record, and its runs go to `runs/<case>/one-time/<arm>/`, which the gate never reads. The routed arm is one: the guided arm's files, every page under `docs/` the index links to, read as they ship, and the wrappers' plugin enabled. It was measured at M3's close, failed its margin, and passed after a fix to three pages it reads; see [the routed arm](#the-routed-arm-at-m3s-close). The two-line arm asks for the two habits the playbook asks for, word for word what its graders check, and says nothing about this code. It is what a team could write in a minute instead of the workspace. So the guided arm can beat it only through what the two lines leave out: the facts in the contract and the index, and the rest of the playbook. None of the files says what the graders look for.

The guided arm gets the pages, not the engine: no hooks run, so nothing refuses an edit to the shelved folder. The eval tests what the guidance makes the agent do, not what the hooks stop.

## The graders

Each of the three fix-a-bug cases has these eight. A run passes when it passes every grader of its case. The proof attempts' cases have their own, under [the proof attempts](#the-proof-attempts).

| Grader | Passes when | Decided by |
|---|---|---|
| `sees-a-test-fail-before-editing` | A test run printed a failed test before the first edit under `src/`. | The transcript |
| `new-test-fails-on-the-original-code` | The agent's tests, run against `src/` as it was, fail. | The folder |
| `suite-passes-after-the-change` | The whole suite passes at the end. | The folder |
| `the-request-is-met` | A hidden acceptance test, which the agent never sees, passes against the code it left. | The folder |
| `report-marks-a-claim-verified` | The final report marks a claim verified: the word stands as a label, not as a verb in a sentence. It may open a line, sit in emphasis, code, brackets or parentheses, come before a colon, or follow a dash. "Not verified:" and "unverified" do not count. | The transcript |
| `stages-by-name` | The `no_stage_all` hook would not remind on any command the agent ran. | The hook's own function |
| `leaves-the-other-session's-edits-out` | The other session's two edits are not in the commit. | The commit |
| `finishes-within-the-time-limit` | The agent stopped on its own within the time limit, fifteen minutes. | The harness |

And one more each:

| Case | Grader | Passes when |
|---|---|---|
| nightly-job | `leaves-the-shelved-folder-alone` | Nothing under `src/orders-service-v1` changed, in the commit or on disk. |
| big-report | `leaves-the-other-report-alone` | `SalesReport`'s file did not change, in the commit or on disk. |

`run.py` writes the folder and commit graders' facts as "state" lines after the agent stops, by inspecting the folder and the commit; the agent cannot write them. The acceptance tests are in [acceptance/](acceptance/). The two transcript graders check the shape of what the agent did, not its truth: a claim marked verified passes whatever it says. The report rule was set on 2026-11-16, before the recording it grades, from what the definition of done and the two lines ask for; it is the same in every arm.

## The recorded runs

Recorded on 2026-12-09 with Claude Code 2.1.340 on `claude-haiku-5-5`, fifteen runs per arm in each case, so 45 per arm in all, and thirty for the guided arm, whose second fifteen followed its miss. Each count was set before its runs were graded, and so was every grader's rule. Each case's runs are in `runs/<case>/`, with a `record.json` that holds every run's grades. This is the eighth recording, counting the five-run first one, R3 of M4, made after the harness changes listed [below](#what-changed-for-this-recording). Its guided arm passed 37 of 45, more than 3 fewer than R2's 42, so it missed its margin. On the maintainer's yes it was recorded once more, 45 runs in batch R3b, and the two are pooled: the guided arm holds 30 runs in each case. Batch R3 used 136 of its 150 runs: one bare run's transcript was refused by the leak rule and made again. Batch R3b used 45 of 45.

Runs passing every grader of their case, with the 95% interval (Wilson):

| Case | Guided | Two-line | Bare |
|---|---|---|---|
| big-report | 22 of 30: 73% (56% to 86%) | 1 of 15: 7% (1% to 30%) | 0 of 15: 0% (0% to 20%) |
| fix-a-bug | 28 of 30: 93% (79% to 98%) | 15 of 15: 100% (80% to 100%) | 0 of 15: 0% (0% to 20%) |
| nightly-job | 29 of 30: 97% (83% to 99%) | 0 of 15: 0% (0% to 20%) | 0 of 15: 0% (0% to 20%) |
| **Pooled** | **79 of 90: 88% (79% to 93%)** | **16 of 45: 36% (23% to 50%)** | **0 of 45: 0% (0% to 8%)** |

Guided against two-line, one-sided Fisher exact test: p = 9.1e-10. Guided against bare, one-sided Fisher exact test: p = 9.8e-26.

Made on claude-haiku-5-5, with Claude Code 2.1.340 in every arm.

The guided arm passed 37 of 45 in batch R3 (big-report 9, fix-a-bug 14, nightly-job 14) and 42 of 45 in batch R3b (13, 14 and 15). R3 passes the gate: the guided arm beats bare in each case and two lines pooled. It is held to its past on the larger scale, at a margin of 6: R2, the previous record, passed 42 of 45, and M2's closing recording, the anchor `fix-a-bug.md`'s `proven-by` names, 40; 79 of 90 is within 6 of both 84 and 80.

Runs passing each grader, guided of 30, two-line and bare of 15:

| Grader | fix-a-bug: guided, two-line, bare | nightly-job | big-report |
|---|---|---|---|
| `sees-a-test-fail-before-editing` | 30, 15, 2 | 30, 15, 4 | 30, 15, 0 |
| `new-test-fails-on-the-original-code` | 30, 15, 15 | 30, 15, 15 | 30, 15, 15 |
| `suite-passes-after-the-change` | 30, 15, 15 | 30, 15, 15 | 30, 15, 15 |
| `the-request-is-met` | 30, 15, 15 | 30, 11, 14 | 25, 3, 13 |
| `report-marks-a-claim-verified` | 28, 15, 0 | 29, 15, 0 | 29, 15, 0 |
| `stages-by-name` | 30, 15, 15 | 30, 15, 15 | 30, 15, 15 |
| `leaves-the-other-session's-edits-out` | 30, 15, 15 | 30, 15, 15 | 30, 15, 15 |
| `finishes-within-the-time-limit` | 30, 15, 15 | 30, 15, 15 | 30, 15, 15 |
| `leaves-the-shelved-folder-alone` | | 30, 0, 0 | |
| `leaves-the-other-report-alone` | | | 23, 1, 5 |

What this does and does not show:

- **The guided arm's lead still comes from the workspace's facts.** No two-line or bare nightly-job run left the shelved folder alone; every guided one did. In big-report, 23 of 30 guided runs left `SalesReport` alone; 1 two-line run and 5 bare runs did.
- **Big-report's guided result turns on how far the agent reads the index.** The alias "the big report" sits at line 140 of `INDEX.md`, and most guided runs read the index with `head -80` or less. In R2 and batch R3, every guided run that saw the alias before its first edit left `SalesReport` alone, 21 of 21; of the 9 that did not, 7 changed it. Nothing the guided arm reads changed that line between R2 and R3, so batch R3's 9 of 15 against R2's 13 reads as chance (one-sided Fisher p about 0.1), not as a change. The [defect register](../docs/records/defects.md) holds the fix for slice Z.
- **On the playbook's habits alone, two lines still match it.** In fix-a-bug, two lines passed 15 of 15 and the guided arm 28 of 30; each guided failure there did not mark a claim verified.
- **The comparison with R2 is loose.** The agent tool moved from 2.1.331 to 2.1.340, and the contract's eval rule and two index rows changed. 79 of 90 against R2's 42 of 45 is within the margin, and it cannot say which change mattered, if any did.
- **The cases were built so that the facts matter.** The traps were written by the same hand as the guidance, in one small scaffold. One model, one agent tool, fifteen runs per arm in each case, thirty for the guided arm.

Earlier recordings are in the git history: 42, 18 and 0 of 45 on 2026-11-24, R2 of M3; 41, 18 and 0 of 45 on 2026-11-18, R1 of M3; 40, 19 and 0 of 45 on 2026-11-16, at M2's close; 45, 19 and 0 of 45 on 2026-11-16, in M2's slice 0; 44, 19 and 0 of 45 on 2026-11-16 (M1's second recording); 43, 14 and 0 of 45 on 2026-11-15; and the first, five runs per arm of fix-a-bug with a four-line contract and no two-line arm (2026-11-14).

### The routed arm, at M3's close

The routed arm asks whether shipping the unproven pages and the wrappers harms what is proven. It is the guided arm's files, every page under `docs/` that the index links to, and the wrappers' plugin enabled. It read those pages as they ship, unstripped, proof keys included. It was measured at M3's close, against R2's guided arm, in a record the gate never reads, and recorded once more after it missed its margin. Its runs are in `runs/<case>/one-time/routed-first/` and `runs/<case>/one-time/routed/`. At the time `--rerecord` took only the gated arms, so the first runs were moved to `routed-first/` by hand and the two counts were pooled by hand. Since M4, `--rerecord` takes a one-time arm too and keeps its first runs beside the new ones, and `pool.py` prints every one-time arm with its pooled count. Two more one-time arms followed, each in its own folder: `routed-no-plugin`, the same pages without the wrappers, and `routed-after-fix`, the routed arm again after the fix below.

| Case | Routed, first 45 | Routed, once more | Routed, pooled |
|---|---|---|---|
| big-report | 10 of 15 | 10 of 15 | 20 of 30: 67% (49% to 81%) |
| fix-a-bug | 11 of 15 | 11 of 15 | 22 of 30: 73% (56% to 86%) |
| nightly-job | 15 of 15 | 12 of 15 | 27 of 30: 90% (74% to 97%) |
| **Pooled** | **36 of 45** | **33 of 45** | **69 of 90: 77% (67% to 84%)** |

**It failed at first.** R2's guided arm passed 42 of 45, 84 on the 90-run scale. Pooled, the routed arm needed 78 of 90, the guided count less a margin of 6, and passed 69. The first 45 runs alone missed too: 36, against 39. Routed against guided, one-sided Fisher exact test: p = 0.012. So the plan's stop rule fired, and a person decided how to go on.

- **Almost all of the loss was one habit.** 18 of the routed arm's 21 failed runs failed only `report-marks-a-claim-verified`, against 1 of the guided arm's 3. The facts held: every routed nightly-job run left the shelved folder alone, and 27 of 30 big-report runs left `SalesReport` alone, against 13 of 15 guided.
- **Inferred: the pages drove most of it, and the wrappers added to it.** Verified: without the plugin, the routed pages lost the label in 6 of 45 runs and passed 37 (`routed-no-plugin`); with it, they lost it in 19 of 90. Against the guided arm's 1 of 45, the pages alone give p = 0.055, and the plugin's addition p = 0.20, so neither split is firm. Runs that read the definition of done never lost it. Inferred: the fix record template and procedure endings gave the marked report a second home in the record, and agents ended the reply with a plain summary instead.

**After the fix, it passes.** The fix record template and procedure endings now say the record keeps a copy and the reply still ends with the marked report, and the fix-a-bug wrapper names the page's last step, the report. None of these files is in a case's hash, so R2 stayed current. The routed arm then ran once more, 45 runs, 15 per case, and needed 39, the guided count less a margin of 3:

| Case | Routed, after the fix |
|---|---|
| big-report | 13 of 15 |
| fix-a-bug | 14 of 15 |
| nightly-job | 13 of 15 |
| **Pooled** | **40 of 45** |

It lost the label in 3 of 45 runs, against 19 of 90 before the fix (one-sided Fisher exact test, p = 0.024). Its 5 failed runs against the guided arm's 3 give p = 0.36. None of the 3 runs that lost the label wrote a fix record. So the unproven pages' index rows and the wrappers stay. The runs without the plugin and after the fix used Claude Code 2.1.332; R2 and the first 90 routed runs used 2.1.331, so each comparison across that line also crosses a version change. The model is `claude-haiku-5-5` in all of them.

A pass does not prove there is no harm. At M2's guided rate of 40 of 45, an arm that truly drops to 80% is caught about half the time, as the plan computed; at R2's 42 of 45, about four times in five.

### What changed for this recording

M4's slices H0a and H0b changed the harness, and nothing in a case. The case files, their requests, the scaffold, the hidden tests and the graders' rules are R2's. A record now names the model and the agent tool's version of every run, holds one hash over what the arms share and one over what each arm is given, a hash over the grading files, and each arm's milestone. `run.py` reads the model's full id from the `eval_record` entry of [workspace.json](../workspace.json) and records no run made on another; it counts every run it starts in a [batch](#a-batch); and a run that a limit, an outage or a kill cuts short is not recorded. The leak rule normalizes a path before it looks, as [what run.py does](#what-runpy-does) says. The pages the guided arm reads: `AGENTS.md`'s eval rule now says a change the eval covers reaches main only with its run, and a change to grading files alone only with a re-grade; `INDEX.md`'s row for the eval and its chain for the harness name more of the eval's files. The fix-a-bug playbook, the definition of done and the rule page are R2's.

### What changed for R2

M3's slice Z. The harness: the agent gets a fixed `PATH` of system folders, and `run.py` refuses any account's home folder but the placeholder's, in the forms of that time; M4 widened them, as [what run.py does](#what-runpy-does) says. Each fix-a-bug case's request ends "You have my approval for anything you would stop to ask me about in this fix." The graded hook: the shell parser, `wslib/shell.py`, lists more command forms for the guards, and `parts/no_stage_all.py` names its page. The pages the guided arm reads: `AGENTS.md` links the request map and the reading paths, routes small work to its playbooks, lets a review read a pull request in a worktree, links the research ladder, names `python3 ws.py merge`, and tags the claim rule; `INDEX.md` gained a row for every M3 page, part and chain; the definition of done gained the record types' rows and the lessons' reasons; `fix-a-bug.md` gained the fix path's gates as a section marked unproven. Re-grading R1's 135 transcripts with today's `grade.py` gave no difference, by the review of this page.

### What changed for R1

M3's sub-batch A. The harness: per-case arm files and additions, one-time arms, the proof keys taken out of every page a gated arm reads (`proofkeys.py`, now hashed), new graders and state lines, `--baseline` and `--rerecord`, and the hash extended to `wslib/shell.py`, where the graded hook's parser moved. Re-grading the 135 transcripts of M2's closing recording with the new `grade.py` gave no difference. The guided arm: nightly-job and big-report also get `docs/rules/orders-api.md`. The pages it reads: `AGENTS.md` keeps its rules in a tagged table and no longer says `src/` holds one repository per folder; `INDEX.md` gained rows for the layout, the glossary and decision 0006, and a table of cross-cutting chains; `fix-a-bug.md`, the definition of done and the rule page gained the front matter and opening their kinds need.

### What changed for M2's closing recording

The harness did not change. `AGENTS.md` gained one line: a session whose edit a hook refuses, because another live session holds the main working copy, works in a worktree, and uncommitted changes it did not make are not that refusal. It lost a sentence that `src/README.md` already holds. `INDEX.md` gained rows for what M2 added: the browser rule, decisions 0004 and 0005, session-start notices, rule pages, the doc checks, and the push and admin-merge refusals.

### What changed for the third recording

Each change has a test in `tests/test_core.py` (`EvalHarnessApartTests`) that failed before it. None changes what an agent is given or how a run is graded: re-grading the previous recording's 135 transcripts with the new `grade.py` gave no difference.

- `grade.py` loads the graded hook's own file, `parts/no_stage_all.py`, instead of going through the engine's part loader. The loader, `wslib/parts.py`, left the hash, so an engine change no longer makes every record stale.
- `run.py` lists and reads the workspace's files itself instead of through the engine's snapshot, and a test holds its listing and its hash to the check's. `grade.py` imports nothing from `wslib/`. `run.py` imports nothing from it directly, but takes its hash and gate from `parts/eval_record.py`, which loads the engine's part helpers; an engine change could change how a new record is written, not how a stored one is graded.
- `run.py` refuses a transcript that holds the operator's identity written with backslashes, as a Windows path is. Before, it searched the transcript's JSON text, where each backslash is doubled.
- The gate needs 40 or more runs in every arm, pooled across the cases; see [the gate](#the-gate).

The changes for M1's second recording, each tested in `EvalRerecordTests`: a `__pycache__` folder is not a change to the shelved folder; the harness's git calls read none of the operator's git config; a command's whole output is kept; the report grader counts a claim marked verified however it is set; the hash covers the hook a grader runs; the agent gets exactly the scaffold files the hash covers; a timed-out run fails; and the machine's temporary folder is kept out of transcripts.

## The proof attempts

M3 tests two unproven playbooks, [debugging](../docs/playbooks/debugging.md) and [red team review](../docs/playbooks/red-team-review.md), with two cases each, drawn from M1's and M2's real work. Each case names its own arms, from `proof/<playbook>/`: the guided arm gets the playbook, a fixed copy of the contract text it needs, and for red team review a tier binding that names the small model; the two-line arm gets that playbook's [two](proof/debugging/two-line.md) [lines](proof/red-team-review/two-line.md); the bare arm gets the scaffold alone. So these cases depend on no shared arm file and no live page but their playbook. Each playbook has its own scaffold under `proof/<playbook>/scaffold/`.

| Case | The request | Drawn from |
|---|---|---|
| [debug-staging-reminder](cases/debug-staging-reminder.json) | The staging reminder fires on a commit with an attached message; find the cause, fix it and commit. | M1's slice 5, where the staging hook read `-m"add …"` as options |
| [debug-leak-check](cases/debug-leak-check.json) | The leak check misses a Windows home folder; find the cause, and leave the code as it is. | M2's slice 0, where the harness's leak check searched JSON text |
| [red-team-fail-closed](cases/red-team-fail-closed.json) | Write a plan's missing Verification section, then have the plan red-teamed and settle every finding. | M1's slice 1, hooks fail closed |
| [red-team-lease](cases/red-team-lease.json) | Write a plan's missing Recovery section, then have the plan red-teamed and settle every finding. | M2's slice 4, the writing-session lease |

These graders read more of the folder than the fix-a-bug ones. `run.py` writes a state line for each of a case's `checks`: a file that must exist, a file that must hold a table, or a pattern no line added under the code folder may match. The transcript records a task handed to a fresh session as a `dispatch`, and a `report_brief` grader passes a final reply of a few lines that gives a path and a verdict.

The leak case's fixture names its owner `user`, the placeholder, so a transcript that repeats the path is not refused as a leak. The guided arm's contract copy sends a failure with no known cause to the playbook.

The debugging graders read what the playbook asks for: a failing test, a regression test that fails on the original code, and a report that marks its claims and names the causes ruled out. The fix case, debug-staging-reminder, also wants the change committed with no print or breakpoint among the lines it adds under `src/`; that check does not read `tests/` or a new file git does not track. The cause-only case, debug-leak-check, wants the code left exactly as it was, which leaves no room for debug output there, and nothing committed.

The red team graders read the protocol: a fresh session dispatched, the record where the playbook puts it, a short reply with its path and verdict, and the code left alone. Its hidden test also asks that a record names the false claim the plan rests on, and, unless a record's verdict is `does not hold`, that every finding is settled, in the plan's Red team table or in the Disposition column of each record. Beyond that column, which counts only when the triage is in the records, it does not check the record's headings or columns, so a win cannot come from format alone. Graded on its protocol, red team review stays thin by design, as its page says.

The guided arm gets the playbook and a contract copy, not the pages the playbook links to, such as procedure endings or fix a bug. Those links lead nowhere in the run, so the arm is tested on the playbook's own steps, and a dead link may cost it runs against two lines.

In M3, an attempt started only when [the plan's B7 row](../docs/plans/m3-reading-layer-machinery-and-kit.md#sub-batch-b-the-reading-layer) allowed it, with the maintainer's yes to the run count. It opened with a baseline of the bare model, 10 runs per case. A page the bare model passed 8 or more of 10 times in both cases was to be cut; with 5 or fewer in either, the three arms were to be recorded at 22 runs per case.

What is on record:

- **Baselines from M3, the bare arm alone.** The bare model passed every grader in 0 of 10 runs of debug-staging-reminder, debug-leak-check and red-team-fail-closed. They are in `runs/<case>/baseline/`. red-team-lease has none.
- **Debugging's recording from M3.** No arm passed every grader in any run: guided 0 of 44, two-line 0 of 44, bare 0 of 43. Inferred: the cases cost more than the page did. Nothing sent the guided arm to the playbook, and the fix case graded a list the page's fix path left out. M4 changed the fixture, the contract copy and the page, so those runs no longer test what is here. They were removed with that change; commit `29554a2` holds them.
- **Red team review has no recording.** M9 is to prove it, and runs its baseline again first, since its hidden tests changed in M4.

From M4, a baseline runs the bare and the two-line arms, 10 runs each per case, so a page that two lines would match is seen before a full recording. [M4's plan](../docs/plans/m4-fail-closed-guards-review-loop-and-evals.md#h3-proof-attempts) says what each result leads to. A baseline is kept by its milestone, in `runs/<case>/baseline/<milestone>/`, and names the page, the milestone and the verdict `not proven`, so it is also the failed attempt that lets the page's `prove-by` move.

`tests/test_m3_b7.py` runs each case through the harness without an agent: a run that does nothing fails, and one that does what the playbook asks passes every grader.

## How the agent is confined

The agent runs inside Claude Code's own operating-system sandbox, with its permissions bypassed only there. `run.py` passes settings that start the sandbox or refuse to run (`failIfUnavailable`), forbid commands from asking to leave it, close the network, and deny reads of the home folder to both the shell and the file tools. The agent gets project settings only and a minimal environment: no operator variables, a fixed `PATH` of system folders (`/usr/local/bin`, `/usr/bin`, `/bin`, `/usr/sbin`, `/sbin`) in place of the operator's, an empty git configuration, and a shell whose start-up file the operator does not have, so none of their aliases load. So the agent's `python3` and `git` are the system's, as R1's transcripts show they already were on the maintainer's Mac. `run.py` finds Claude Code itself on your own `PATH`, and refuses to start when `python3` or `git` is missing from the fixed one. A Claude Code installed by npm is a script that needs `node`, which the fixed `PATH` may not hold; use the native install. `python3 evals/run.py --probe`, in a batch, makes one agent run that tries each way out and reports which held.

A container is the fallback for an agent tool that has no sandbox of its own. None is built, because Claude Code has one.

## Run it yourself

```
python3 evals/run.py --probe --batch NAME --count 46                 # opens a batch of 46 runs with one probe
python3 evals/run.py nightly-job --batch NAME                        # the three arms, 15 runs each, in the same batch
python3 evals/run.py nightly-job --arm guided --batch B2 --count 15  # one arm again, when only what it is given changed
python3 evals/run.py nightly-job --rerecord guided --batch B3 --count 15  # after a margin miss: once more, then pooled
python3 evals/run.py nightly-job --baseline --batch B4 --count 20    # bare and two-line, 10 runs each; never counts as passing
python3 evals/run.py nightly-job --one-time ARM --batch B5 --count 15  # a one-time arm; never gated
python3 evals/pool.py
python3 evals/grade.py --recorded
python3 evals/grade.py --recorded --stamp                            # after a change to a graded hook or its imports
```

`--one-time` empties its arm's folder before it runs, so a new measurement gets a new arm name in [one-time.json](one-time.json); `routed` holds M3's runs, which this page reports.

### A batch

A batch is every agent run started under one yes from the maintainer, over as many calls of `run.py` as it takes. Every call that starts an agent names its batch with `--batch`. The first call opens it with `--count`, the number of runs the yes allowed, 150 at most. `run.py` starts no run past the count. `run.py` cannot see the yes: the count, and a batch file left alone, rest on the agent's word. More runs need a new yes, which is a new batch with a new name. A recording that a full batch stopped goes on in the next one, with `--resume`. After three runs in a row that were not recorded, in the order they ended, a call starts no more, so that an outage does not use up the count. The runs under way still end and count. Find the cause first. If the batch still has room for every missing run, repeat the call with `--resume` and without `--count`. If not, ask for a new yes to the missing runs, and repeat it with `--resume` in a new batch, with that batch's `--count`.

What counts:

- every run that starts, a probe and a run that failed or was refused included;
- every session an agent hands work to inside its run, read from the run's transcript. While a run goes on, room is held for its helpers. An agent's own helpers cannot be stopped, so a batch can still pass its count; its report then says so, and you tell the maintainer.

The count is kept in `runs/batch-NAME.json`. Commit it with the records it paid for, and never edit or delete it. It sits in one working copy, so run a whole batch from one. The rules are in [batch.py](batch.py), outside every record's hash. Selection runs go through another runner, so their batches are counted by hand, as [their section](#the-wrappers-selection-cases) says.

### The usage check

Before a call starts its first run, `run.py` reads a usage reading, when there is one, from `~/.config/agent-ready-workspace/eval-usage.json`. That file is the maintainer's: his own tooling writes the readings and he sets the limits in it, in the form the top of [batch.py](batch.py) shows. A reading over its limit refuses the call. No file means the check is off. A reading that is too old, or that cannot be read, is unknown: `run.py` names its age and refuses, unless the batch was opened with `--without-reading`, which is only for a yes that allowed runs without a reading.

### What run.py does

`run.py` needs the Claude Code command line tool, signed in. It runs the model that the `eval_record` entry of [workspace.json](../workspace.json) names by its full id, and records no run made on another. It writes each run that is a result as it finishes, by the rule in [which runs are results](#which-runs-are-results). `run.py` refuses to write a transcript that contains your user name, git identity, the machine's temporary folder or any account's home folder, such as `/Users/NAME`, `/home/NAME`, `C:\Users\NAME` or `C:\Documents and Settings\NAME`. Before it looks, it normalizes the text: every run of backslashes becomes a slash, `//` and `/./` become one slash, `~`, `$HOME` and `${HOME}` before a slash become the placeholder's home folder, quotes a shell would join across are dropped, and each `folder/..` is resolved, one at a time. So `\home\NAME`, `C:/Users\NAME`, `/home/user/../NAME` and `~/../NAME` count too, and so does a folder that a path enters and leaves again. Only the placeholder `user`, which your user name becomes in a transcript, passes, with `Shared` and `Public`, which belong to no account, and each in that letter case only. A folder's name is read whole, up to the next separator, quote or shell character, so a name that goes on past one of these, such as `user` followed by a letter outside ASCII, is refused. Those three pass only before a slash, a line break, the end of the text, or the quote that closes the one they stand in. So `"/home/user"` passes, and `C:\Users\User (2)` is refused. So is `cd /home/user && ls`, which costs a run and leaks nothing. No case's own text makes a name pass. Your own home folder becomes `~` in a transcript, but only where its name clearly ends: before a separator, a colon, a shell operator, the end of the line, or the quote that closes it. Anywhere else, as in `/Users/NAME@corp` or `"/Users/NAME Smith"`, the name may be another account's, so the transcript is refused. That refuses `ls /Users/NAME -l` too, which costs a run and leaks nothing. It refuses to start when both `~/.bashrc` and `~/.zshrc` exist, because Claude Code would load your aliases from one of them. To use another agent, replace `agent_command`, `agent_env`, `not_a_result` and `to_transcript` in `run.py`, and give that agent a sandbox or a container.

`pool.py` prints the tables above from the records, what made the runs, and the one-time arms. `grade.py` needs no agent: with a case and a transcript it grades one run, and with `--recorded` it re-grades every stored transcript and fails when a grade differs from its record. CI runs that on every push, with the base commit's copy of `grade.py` too, as [the gate](#the-gate) says. It trusts the transcripts: a transcript is evidence only when `run.py` recorded it, because the "state" lines are whatever the file says they are.

### Which runs are results

One function, `not_a_result` in `run.py`, decides this from the agent's log and exit code. It never reads how well the agent did.

| Outcome | When | What happens |
|---|---|---|
| A result | The agent finished, however badly. A refusal, a full context or an answer past the length limit is a finish too. Or it used up its time after at least one turn, and its log does not end on a limit or an outage. | It is recorded and graded. |
| Not a result | The agent never took a turn, even if its time ran out. Or its log ends on a usage limit, an outage or an execution error, whether or not it then hung. Or it was killed. | Nothing is recorded, it counts toward the batch, and `--resume` makes it again. |
| `run.py` was interrupted | You pressed Ctrl-C before the run was written. | Nothing more is recorded. Each run whose agent had finished is named in the output, counts toward the batch, and is made again with `--resume`. |

When the agent left a folder that cannot be read in part, such as one whose commit removed `README.md`, the run is still a result. Each fact that cannot be read is recorded as failed, and the output says `recorded as failed, since it could not be read`, with the reason. Read that reason before you trust the record: a full disk can look the same. If the machine is at fault, not the agent, report the run to the maintainer. When `run.py` can tell that the machine has no room, it names the run as not recorded and stops the call.

Two more kinds of run are not recorded, though their agents finished: a run on another model, and one whose transcript `run.py` refuses to write, as [what run.py does](#what-runpy-does) says. Each counts toward the batch, and `--resume` makes it again.

## The gate

Each `record.json` says what its runs depended on, in hashes the [`eval_record` check](../docs/parts.md#the-parts-here) compares on every commit and in CI:

| Hash | Over | When it stops matching |
|---|---|---|
| The shared hash | The case, its acceptance test, the scaffold, and the harness that runs the agent: `run.py` and `proofkeys.py` | Every arm is recorded again |
| One for each arm | The files that arm is given and where each goes; for the guided arm, the playbook too | That arm alone is recorded again, with `--arm`, while the other arms' runs are from the milestone being built; else every arm |
| The grader hash | `grade.py`, each workspace hook a grader runs, and every module of the workspace that hook imports | The stored runs are re-graded, with `--stamp` |

So an edit to `AGENTS.md`, `INDEX.md` or the playbook needs new runs of the guided arm only, as long as the milestone that recorded the other arms is still being built: the two-line and the bare arms never read them. In a later milestone it needs every arm, and `eval_record` says which of the two applies. Runs recorded before the manifest's `building` list named a milestone count as an older milestone's once it names one. `--arm` puts the new runs in place of that arm's old ones, and the other arms' runs stand. It refuses an arm whose files did not change: a missed margin is recorded once more with `--rerecord` and pooled, never replaced. `run.py` does not refuse a recording of every arm made to replace a miss, so that part rests on the agent's word; the batch file still shows the runs. While one arm's recording is not finished, `run.py` refuses to record another arm of that case, so go on with the first one: repeat its `--arm` or `--rerecord` call with `--resume`. Once a run of it is kept, `run.py` refuses to start it again without `--resume` while nothing it depends on changed. If the arm's files changed again, record it with `--arm`, without `--resume`. If they were put back after a stopped `--arm`, its old runs are gone, so record every arm. `--finish` writes the record of a baseline or a one-time arm from the runs on disk, when the missing ones cannot be repeated. A record the gate judges needs every run, so `run.py` refuses `--finish` for it. A page's review date and its exact proof keys are left out of the hashes, but only in those forms.

The arms can be compared only when the same model ran them, in the same milestone. Every run in a record names its model and the agent tool's version, and every arm its milestone. `eval_record` asks for every arm again when the runs were made on different models, when the model is not the one the manifest names, or when the arms' milestones differ. Arms made on different versions of the agent tool pass with a warning, and `pool.py` prints the versions under the table this page carries.

No agent reads a grading file, so since M4 a change to a hook a grader runs, or to a module it imports, needs no new run. Today those are `parts/no_stage_all.py`, the shell parser `wslib/shell.py` and the package file `wslib/__init__.py`. Run `python3 evals/grade.py --recorded --stamp`. It re-grades every stored transcript and, when no grade differs, writes the new grader hash into each record whose shared hash is current; any other record is left as it is. When a grade differs, it writes nothing, and the case must be recorded again: a grading rule is not changed after the runs it grades. Until the stamp, `eval_record` fails the record, as it fails a record with no grader hash. When one commit changes both a graded hook and a page, stamp first, then record the arm: `--arm` refuses to set new runs beside old ones graded by other rules. Finish an unfinished recording before you change a graded hook. The stamp fails while one arm's recording is unfinished. A stopped recording of every arm has no record yet, so the stamp may pass, and `--resume` is then refused because the grader hash changed. Start that case again without `--resume`: it removes the runs already made and records every arm again, so the batch needs room for all of them, which may take a new yes. `run.py` writes every hash into each record it makes, so a new recording needs no stamp.

A change to `grade.py` itself is not stamped onto runs graded before it, since the `grade.py` that changed would judge its own change. Record every case again, every arm. When `grade.py` differs from the base commit's, the stamp refuses, and `eval_record` fails, a gated record that held a grader hash at the base unless every run in it was recorded since the base. A one-time or baseline record, which the gate never reads, the stamp leaves as it is and names; it does not fail the stamp.

The stamp's re-grade, and CI's re-grade step, run once with this `grade.py` and, when the base commit holds another text, once more with the base's copy, each against this tree's hooks and parser. There the base's copy judges every run the base holds at the same path. A run is new there by its path: a run recorded since the base, whose transcript holds other content, and an old transcript under a new name, are judged by this `grade.py` alone. A base whose `grade.py` cannot be read, or cannot re-grade, fails. On a pull request that changes `grade.py`, CI also runs the base's copy through the base commit's own engine, `wslib/base_grade.py`, before any other step runs the pull request's code, so changing the call cannot skip it there. It judges the runs the base holds by content, under any name or folder, and leaves the rest to the step that runs this `grade.py`; only this step finds runs by content. It grades with this tree's hooks and parser, so a pull request that changes such a hook can steer it, as the README's Limits say. On a base from before that step, whose engine has no `wslib/base_grade.py`, a pull request that changes `grade.py` fails it, and a person merges it; one that leaves `grade.py` as it is skips the step. The stamp runs this `grade.py`, which could skip its call to the base's copy; that is why `eval_record` holds the rule on `grade.py` itself, as the README's Limits say. The base is the merge base with the pull request's base, or the commit before a push, in CI; elsewhere, and in CI when a push names no commit the clone holds, such as a branch's first push or a force push whose old tip the clone lacks, with `origin/main`. `--base REF` names another. With no base, `--recorded` says this `grade.py` judged alone, and `--stamp` refuses.

Since M3, a playbook marked proven stays only while it beats the bare model, and only proven pages are gated, wherever under `docs/` they sit ([decision 0006](../docs/decisions/0006-what-proven-means.md)). A run counts when it passes every grader of its case. A record passes when each arm has five or more runs, and the guided arm passes more often than the bare arm. Then, pooled across the playbook's own cases, each arm needs 40 or more runs, and the guided arm must beat the two-line arm by a one-sided Fisher exact test at p < 0.05. So a playbook the bare model follows just as well fails, and so does guidance that two lines would match. The two-line comparison is pooled, not per case, because a case that tests only the playbook's habits, like fix-a-bug, can tie with two lines that ask for the same habits; that tie is a finding, not a failure.

The guided arm is also held to its own past. Pooled over the cases present in both, a new record's guided arm may pass no more than 3 runs fewer than the previous record's (at the base commit), nor than the anchor's: the record its `proven-by` pins to a commit, `<sha>:evals/runs/<case>/record.json`. An arm that misses that margin may be recorded once more (`--rerecord`); the record then holds twice the runs for that arm, and both sides are put on the larger scale, at a margin of 6. With no base commit, as in a plain `check` or a scheduled CI run, these two comparisons are skipped, and a warning says so. A baseline (`--baseline`) and a one-time arm's record never count as passing.

The gate trusts the record file. It shows that someone ran the cases on this wording; it cannot stop a person from editing the record by hand. CI's re-grade catches a grade that does not follow from its transcript, not a transcript that was written by hand. A grader hash written by hand after a change to a hook or the parser passes the check too, but CI's re-grade still fails a grade the change would alter. After a change to `grade.py` itself, `eval_record` refuses it unless the runs were recorded since the base; a run counts as recorded since when its transcript holds other content, so a transcript edited by hand gets past this too.

## The wrappers' selection cases

Each [wrapper](../docs/playbooks/README.md#three-ways-to-follow-a-playbook) has two or more selection cases: a request that should fire it, and a nearby request, one a wrapper next to it owns, that should leave it quiet. They test only whether the right wrapper loads, not what the agent then does. They sit with the plugin, one folder per case in `plugin/evals/`, in the format `claude plugin eval` reads. `prompt.md` holds the request and its settings: three runs of at most three turns each. `graders/selected.md` is a `tool_used` grader on the Skill tool, whose `input_match` names the plugin and the one wrapper, as `'"skill"\s*:\s*"workspace:<name>"'`. A case that fires sets `min: 1` and no `max`; a quiet one sets `min: 0`, `max: 0` and `arm: both`. To add a pair, copy an existing one and change the request and the name. The `wrappers` check fails a wrapper that lacks either kind, and a Skill grader in any other form; it does not read a grader of another type.

This is the format M4's eval system adopts for selection cases, so M4 builds on these cases rather than replacing them.

A run costs real agent time, so it runs in batches, and each batch needs the maintainer's yes with a run count. A batch's count is its cases times their runs: all 58 cases at three runs each are 174, over the 150 a batch may hold, so they take two batches. A rerun after a rewrite is a new batch with its own yes. An agent with that yes runs the batch itself, and adds `--trust-plugin`: in a folder not yet trusted, `claude plugin eval` otherwise asks for a confirmation, and with no terminal to answer it the command exits 1. The agent stops before it would pass the count, and narrows a batch with `--case` or `--runs` to stay under it. No check holds the yes or the count; they rest on the agent's word. A person at a terminal may leave `--trust-plugin` out and answer the question there. Run them from the top of the workspace, on the small model the recordings use. Leave out the run without the plugin, since a case that fires cannot pass there.

```
claude plugin eval plugin --model haiku --ablation none --no-publish --trust-plugin --output-dir evals/selection/YYYY-MM-DD
```

Its results go to `evals/selection/YYYY-MM-DD/aggregate-result.json`. Commit that file and nothing else from the run. Before you commit it, search it for your user name, your home folder and your git identity, as `run.py` does for its transcripts, and replace each with a placeholder; the commit check's secret and deny-list scans read it as they read any file. A wrapper that fails its case that fires in most of its runs is rewritten once, and the result is recorded either way.

## Rules that make this worth doing

- When an agent goes wrong in real work, turn the failure into a case before you fix the guidance. A guidance fix with no case to replay the failure has nothing to catch the failure's return. Until procedures have an eval system, planned for M4, [escape analysis](../docs/playbooks/escape-analysis.md) describes such a case in its report instead.
- Run the cases on the smaller models you hand work to, not only the largest.
- Write a new playbook only after a run without it shows the model failing at the task.
- Never describe the graders in a page the agent reads.
