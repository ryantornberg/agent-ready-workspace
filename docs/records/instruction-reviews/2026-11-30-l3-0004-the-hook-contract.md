---
kind: record
last-reviewed: 2026-11-30
covers: docs/decisions/0004-the-hook-contract.md
reviewed-at: 840689b, with the uncommitted change of the L3 builder
---

# Instruction review: docs/decisions/0004-the-hook-contract.md

This records the instruction review of M4 slice L3's change to decision 0004, for its author and whoever works down it.

**In short:** 3 findings, none blocking: 2 contradiction, 1 placement.

## Scope

In scope: the uncommitted diff against 840689b to this page. That is the new before-edit need `"exists"`, the new `"review"` row of "Shell events", the rewritten `review_gate` row and the new `review_records` row of the exceptions table, and the L3 amendment paragraph. The rest of the page was read for lines the change makes stale, the G4 amendment and "What it gave up" among them.

Code read in the worktree: `parts/review_gate.py`, `parts/review_records.py`, `wslib/prcalls.py`, `wslib/mark.py` (`_git`, `_batch`, `Source`, `status`, `pull_request_facts`, `_pull_request_fact`), `wslib/dispatch.py` (`_git`), `wslib/gitcall.py`, `wslib/runner.py` (`LazyEvent`, `shell_event`, the before-edit `exists` fact), `wslib/parts.py` (`NEEDS`), `parts/outward_write.py` (`ALLOWED`). Plan: sections "L3" and "G2 to G4 after Q128". Pages read beside it: `AGENTS.md`, `README.md`, `docs/parts.md`, decision 0022.

Run: `review_gate`'s `decide` on about 25 command lines; `python3 -m unittest tests.test_core`, which reads this page's exceptions table, 240 tests OK; `python3 ws.py check`, exit 0. Verified.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | placement | The amendments at the end of "Decision": the G4 amendment and the new L3 paragraph | Not blocking. The L3 paragraph was inserted between the G4 amendment's opening line, "five changes to the shell guards", and its five bullets and closing `secrets_shell` line. The bullets now sit under the L3 paragraph. A reader takes the readers' rule, the git folder, the second list, the gh allow list, `person_only` and the discard forms as L3's, and the G4 line names five changes with nothing under it. The L3 paragraph belongs after the G4 amendment's last line. Verified, read. | fixed: the L3 paragraph now follows the G4 amendment's bullets and its closing line |
| 2 | contradiction | "Shell events", the `"review"` row, against "Where the engine does the rest" and the paragraph after the "`git push`" bullets; also "What it gave up" | Not blocking. The page says git runs in `wslib/gitcall.py`, which strips the variables git sets for a hook and stops each call at a time limit. It says the facts are worked out through `gitcall.py` and its limit, and that a fact the limit cuts off is unresolved, so the guard refuses. The `"review"` fact does neither. `wslib/mark.py` runs git through `dispatch._git`, a `subprocess.run` with no timeout and no stripped environment, and `_batch` runs `git cat-file --batch` the same way. A slow or stuck git then hangs the hook instead of making the fact unresolved. The row labels no exception. Verified, read: `mark._git` calls `dispatch._git`; `pull_request_facts` reaches `status` and `Source`, which call `_git` and `_batch`; neither passes `timeout`. | fixed: the L3 amendment names the exception: the `"review"` fact's git calls run without `wslib/gitcall.py`'s time limit, and the README's limits say a hung git holds the command |
| 3 | contradiction | The G4 amendment, the bullet "gh writes pass by an allow list" | Not blocking. The bullet still says "`gh pr ready` stays on the list until slice L6's `ws.py ready` replaces it." L3 adds `ws.py ready`, and the new L3 paragraph says `review_gate` refuses an agent's `gh pr ready`, in every repository. `outward_write`'s list still holds it, and the part's comment still names L6. The page leaves both statements standing, so a reader cannot tell whether `gh pr ready` passes on a listed repository. Verified, run and read: `review_gate`'s `decide` refused `gh pr ready 5`; `ALLOWED` in `parts/outward_write.py` holds `("pr", "ready")` under a comment naming slice L6. | fixed: the L3 amendment says `outward_write`'s list holds `gh pr ready` until slice L6 removes it, and that `review_gate` refuses it first |

## Checked with no finding

- step: every module and function the new rows name exists and does what they say. `gitrules.fold` and `gitrules.named` are what `review_gate` imports, `gitrules.fold` is what `review_records` imports, and `wslib/prcalls.py` imports only `re` and `json`. `"exists"` and `"review"` are in `wslib/parts.py`'s `NEEDS` for their events. The runner sets `exists` from `os.path.lexists` of the absolute path. Verified, read.
- enforcement: the test that reads the exceptions table, in `tests/test_core.py`, passed with both new parts present. The `"review"` fact is worked out only when a hook reads it, through `LazyEvent`, and only for a `create` call, as the row says. Verified, run and read.
- trigger: the **In short** line describes what a part may read and names the guards' main refusals. The review records guard is one part's detail, which the amendment and the table carry. Verified, read.
- eval-case: a decision record asks no behavior of an agent. Verified, read.

## Re-check

A fresh session at the driver tier re-checked the page on 2026-11-30, at f34e739, where the fix round is committed: the page as `git diff 434f429 f34e739 -- docs/decisions/0004-the-hook-contract.md` changes it, and the code fixes of 1e9765a. Code read at f34e739: `parts/review_gate.py` (`OWN_COMMANDS`, `_own_command`), `parts/outward_write.py` (`ALLOWED`), `wslib/mark.py` (`_git`, `_batch`), `wslib/dispatch.py` (`_git`). Run: the full before-shell chain on the command lines named below; `python3 ws.py check`, exit 0.

| # | Verdict | Evidence |
|---|---|---|
| 1 | Settled. | The G4 amendment's five bullets and its `secrets_shell` line now come before the L3 paragraph, which is the last amendment. Verified, read. |
| 2 | Settled. | The L3 amendment names the exception to "Where the engine does the rest", and the README bullet "`review_gate` judges the branch as origin last told this clone" says a git that hangs holds the command. `mark._git` still calls `dispatch._git`, a `subprocess.run` with no `timeout`, and `_batch` runs `git cat-file --batch` the same way. Verified, read. |
| 3 | Settled. | The L3 amendment says `outward_write`'s list holds `gh pr ready` until slice L6 removes it, and that `review_gate` refuses it first. `ALLOWED` still holds `("pr", "ready")`, and the chain refuses `gh pr ready 5` with "Refused by review_gate". The G4 bullet still says "until slice L6's `ws.py ready` replaces it"; an amendment speaks for its own date, and the later one corrects it. Verified, run and read. |

What a fix broke:

- Not blocking, contradiction. The exceptions table's `review_gate` row says "a command that names one passes only when its program only reads, as the git folder's readers' rule says." Since 1e9765a, which settled the README's finding 1, the review's own `ws.py` commands may name the records too: `OWN_COMMANDS` lists `review collect`, `mark`, `status`, `gate` and `dispatch`. The chain passes `python3 ws.py review collect --carry docs/records/reviews/findings/m4-old/0123456789ab.md`, and the part's own refusal says "or the review's own ws.py commands, may name it there". Name that exception in the row. Verified, run and read.

What the first reading missed:

- Not blocking, enforcement. The L3 amendment says `review_gate` refuses "a write to the review's records or a session transcript". It refuses a write at or under those paths only, not a write to a folder above them, such as `rm -rf docs/records` or `git clean -fd`. This is recorded in full in the README record's re-check. Verified, run.

## Re-check 2

A fresh session at the worker tier re-checked fix round 2 on 2026-11-30, at 108e228, all committed: the page as `git diff f34e739 108e228 -- docs/decisions/0004-the-hook-contract.md` changes it, the `review_gate` and `person_only` rows of the exceptions table, and the code of 94677c1. Items R1 and R2 are the first re-check's bullets under "What a fix broke" and "What the first reading missed". Code read at 108e228: `parts/review_gate.py` (`OWN_COMMANDS`, `_own_command`, `_placed`, `_above`), `parts/person_only.py` and `wslib/wscalls.py` (their imports). Run: the full before-shell chain on each command line named below; `python3 ws.py check`, exit 0; `python3 -m unittest tests.test_core`, which reads this page's exceptions table, among 440 tests OK.

| # | Verdict | Evidence |
|---|---|---|
| R1 | Settled. | The `review_gate` row now names the exception: a command that names a record passes when it is one of the review's own `ws.py` commands, run with this working copy's `ws.py`, which `wslib.wscalls` finds as `person_only` does. The chain passes `python3 ws.py review collect --carry docs/records/reviews/findings/m4-old/0123456789ab.md` and `python3 ws.py review round --request docs/records/reviews/findings/x.md`, and refuses `python3 /tmp/other/ws.py review collect --carry ...` with "python3 names ...". `parts/person_only.py` imports `wslib.wscalls`, which imports only `re` and `secretrules`, as the `person_only` row says. Verified, run and read. |
| R2 | Settled, through the README. | The L3 amendment is unchanged. The guard now refuses a write to `docs`, `docs/records` and `docs/records/reviews` (the chain refuses `rm -rf docs/records` and `mv docs /tmp/d`), and the commands it still misses, `git clean -fd`, `git stash -u` and `rm -rf ~/.claude/projects`, are named in the README's limits and in an open row of the defect register. A decision record states what a part refuses in general; the README carries its limits. Verified, run and read. |

What a fix broke: nothing found. The row's new clause, "`gitrules.place` places each write from the folder a `cd` entered", holds: the chain refuses `cd docs && rm -rf records` and `(cd docs; rm -rf records)`. Verified, run.

What the first reading missed:

- Not blocking, contradiction. The L3 amendment says `review_gate` refuses a pull request "while its pushed tip has no review mark". The gate refuses whenever the pushed tip does not read `reviewed`, which includes a tip whose mark is on an ancestor with a later code commit (`delta`). `docs/parts.md` and the review orchestrator say "does not read `reviewed`", and git-host operations' finding 4 was this same wording. Say "while its pushed tip does not read `reviewed`". Verified, read: `_pull_request` in `parts/review_gate.py`, and the case "gh pr create --draft on machinery whose tip reads delta is refused".

Author's disposition of re-check 2, in fix round 3: fixed: the L3 amendment says the gate refuses a pushed tip that does not read `reviewed`, as with no mark, a `delta` or a forged mark.

## Re-check 3

A fresh session at the driver tier re-checked fix round 3 on 2026-11-30, at b3acd7d, all committed: the page as `git diff 108e228 b3acd7d -- docs/decisions/0004-the-hook-contract.md` changes it, the L3 amendment, and the code of 81b5e8a, which changes a gate. Item S1 is re-check 2's bullet under "What the first reading missed". Code read at b3acd7d: `parts/review_gate.py` (`NEEDS`, `_tops`, `_cwd`, `_own_top`, `_own_command`, `_above`, `_pull_request`), `wslib/runner.py` (`shell_event`, `worktrees_fact`), `wslib/parts.py` (`NEEDS`), `wslib/gitcall.py` (`run`). Run: the full before-shell chain, `bash wslib/launch.sh ws.py hook before-shell --tool claude-code`, on each command line named below; `python3 -m unittest discover -b tests`, 1107 tests OK; `python3 ws.py check`, exit 0.

| # | Verdict | Evidence |
|---|---|---|
| S1 | Settled. | The L3 amendment now says the gate refuses a pull request "while its pushed tip does not read `reviewed`, as with no mark, a `delta` or a forged mark". `_pull_request` passes only when the answer is `reviewed`, and the chain refuses `gh pr create --draft --base main --head m4/l3 --title x --body y` with "its pushed tip b3acd7d9b5cf reads none". Verified, run and read. |

What a fix broke:

- Not blocking, contradiction. The exceptions table's `review_gate` row still says the review's own commands are "run with this working copy's `ws.py`". Since 81b5e8a, `_own_command` takes `ws.py` or a launcher at the top of any working copy of this repository, read from `git worktree list`. For a session in the main copy, the chain passes `cd .claude/worktrees/m4-l3 && python3 ws.py review collect --carry docs/records/reviews/findings/m4-old/0123456789ab.md` and the same command by the worktree's absolute path. `docs/parts.md`'s row says "at the top of a working copy of this repository"; say the same here. Verified, run and read.
- Not blocking, contradiction. 81b5e8a adds a before-shell need, `"worktrees"`, to `wslib/parts.py`'s `NEEDS` and to `review_gate.NEEDS`; `worktrees_fact` works it out with `git worktree list --porcelain`. The "Shell events" table has no `"worktrees"` row. Its opening also says each fact can come back unresolved, and a guard refuses a command whose fact is unresolved. This fact has no unresolved state: when git fails or runs past `gitcall.run`'s 10-second limit, `tops` is empty. Then `_above` refuses no write to `docs/` or `docs/records/`, while `_own_command` refuses every own command that names a record. Add the row, and give the fact an unresolved state the guard refuses on, or name the exception. Verified, read; the path when git fails is inferred from the code, not run.

What the first reading missed: nothing found.

Author's disposition of re-check 3, at the settle: both fixed: the exceptions row says the own commands run with `ws.py` or a launcher at the top of any working copy of this repository, and the shell events table gains `"worktrees"`, naming its missing unresolved state (a defect row too).
