---
kind: record
last-reviewed: 2026-11-29
covers: docs/decisions/0005-concurrent-sessions-and-the-edit-ledger.md
reviewed-at: e27280d, with the uncommitted change of the G4 builder
---

# Instruction review: docs/decisions/0005-concurrent-sessions-and-the-edit-ledger.md

This records the instruction review of M4 slice G4's change to decision 0005, on concurrent sessions, for its author and whoever works down it.

**In short:** no findings.

## Scope

In scope: the uncommitted diff against e27280d to this page: the amendment dated 2026-11-29 for slice G4, its three bullets on the discard forms, and the paragraph on `ws.py ledger --close`. The rest of the record was read for statements the amendment extends or makes stale: the **In short** line, the list of what `no_discard` refuses in the main working copy and from any working copy, and "What a worktree's push sends".

Code read at e27280d: `parts/no_discard.py`, `wslib/shell.py` (`DISCARD_LONG_OPTIONS` and the prefix reading in the git call's facts), `parts/person_only.py`, `wslib/review.py` (`not_a_person`), `wslib/runner.py` (`command_ledger`), and the G4 cases of `no_discard` and `person_only`. Plan: sections "G4: Guard gaps outside the parser" (discards, person-only commands, the ledger's close) and "G2 to G4 after Q128", and criterion 11. Pages read beside it: `AGENTS.md`, `INDEX.md`, decision 0004, decision 0022, `README.md` (the `no_discard` row and bullet, the `person_only` row and bullet), `docs/parts.md` (the ledger table and the `no_discard` and `person_only` rows).

Run: `no_discard`'s `decide` on 66 git lines in three settings taken from its own cases: the main working copy with another live session holding the lease, a linked worktree with the lease held, and the main copy with the lease free. `person_only`'s `decide` on 32 lines, and the full before-shell chain in the worktree on `git switch --d main`, `git reset --har`, `git checkout a.py` and `python3 ws.py ledger --close`. `tests.test_core.StagingAtTheCommitTests` passed, which holds `test_an_agent_cannot_close_the_ledger`. Verified.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: each form the first bullet names is refused in the main copy with the lease held: `checkout-index -f -a`, `-a` and `-f a.py`; `update-ref` of `HEAD`, `refs/heads/...` and `refs/custom/x`, and `-d` of a branch; `restore a.py` and `restore --staged a.py`; `checkout -- a.py`, `checkout -- '*.py'`, `checkout ./a.py`, `checkout src/`, `checkout HEAD a.py` and `checkout main a.py`; `rm a.py` and `rm --cached a.py`; `clean -f`, `-d`, `-fdx` and `-i`. These pass, as the bullet says: `update-ref` of a tag, a note or a remote-tracking ref, `checkout-index a.py`, `rm -n`, `clean -n`, `--dry-run` and `-nf`, and `git checkout a.py`. The second bullet holds in a worktree: `update-ref refs/stash HEAD`, `-d refs/stash` and `--stdin` are refused there, while a hard reset passes. The third holds: `git reset --har` is a hard reset, and `git switch --d main` is refused in a worktree with the lease held. The amendment extends "a forced clean" in the older list without contradicting it, and agrees with `docs/parts.md` and decision 0004. Verified, run.
- step: the page asks nothing of an agent but to leave `ledger --close` to a person. The `person_only` refusal message names what to do instead, `python3 ws.py ledger --add PATH` for a file the session wrote through the shell. That command passes the hook, `$F` as its path included. Verified, run.
- trigger: the amendment is dated, names its slice, and sits after the list it extends; the `decisions` check passes. The **In short** line's "git commands that would drop that session's work are refused" covers the new forms without naming them. Verified, read and run.
- enforcement: "the command refuses itself when the agent tool's marker variable is set or standard input is not a terminal" holds: `command_ledger` calls `not_a_person` before it empties the ledger, and the test sets `CLAUDECODE`, then clears both markers with a non-terminal standard input, and sees the ledger left open each time. The hook refuses `ledger --close` and `--cl`, and passes `--c`, which argparse refuses itself as a prefix of `--close` and `--committed`. Verified, run.
- placement: the reason `git checkout a.py` passes, that the words cannot tell a file from a branch, is stated here and in the README, where an agent meets it. Whether the guard should ask git at hook time whether such a branch exists is a question for the slice's code re-check, not for this page. Inferred.
- eval-case: a decision record asks no behavior of an agent; `ws.py check`'s `eval_record` raised nothing for this page. Verified.

## Re-check

A fresh session at the driver tier re-checked the fix round on 2026-11-29, at d6f2562: the page as `git diff e27280d d6f2562 -- docs/decisions/0005-concurrent-sessions-and-the-edit-ledger.md` changes it, judged by the blocking rule of the plan's section "G2 to G4 after Q128". The first reading had no findings, so this reads the round's changes: the whole-index forms, the bullet "One operand, a revision or a path", and the named paths that pass. Code read at d6f2562: `parts/no_discard.py` (`ONE_OPERAND`, `MAIN_ONLY`), `wslib/shell.py` (the checkout, restore, rm and reset forms), `wslib/shellfacts.py` (`operand_kind`). Run: `no_discard`'s `decide` on 31 lines with the lease held by another live session, with and without an `operands` fact; `operand_kind` in a throwaway repository; the G4 test files (278 tests, OK).

| # | Verdict | Evidence |
|---|---|---|
| — | No earlier findings. | The first reading recorded none. Its placement line, on `git checkout a.py` passing, is overtaken: fix round 1 refuses that line when `a.py` is a file and no revision, as the new bullet says. Verified, run. |

What a fix broke: nothing found. The named-path forms pass and the whole-index forms are refused, as the first bullet says: `git restore --staged -- src/a.md`, `git restore --staged src/a.md`, `git rm --cached src/a.md`, `git reset -- src/a.md` and `git reset HEAD src/a.md` pass; `git reset`, `git restore --staged .`, `git restore --staged :/` and `git rm --cached -r .` are refused. With an `operands` fact, `git checkout README.md` (a path) is refused and `git checkout topic` (a revision) passes; with none, both are refused. Verified, run.

What the first reading missed, or the round added:

- **Blocking.** enforcement. The bullet "One operand, a revision or a path" says such a call "is judged by what git reads the operand as in the main copy". A tracked file that another session deleted and did not stage is not. Git reads `git checkout b.md` as a path and restores the file from the index, undoing that session's deletion. `operand_kind` returns `neither`, since no file of that name exists, and `no_discard` passes `neither`. `git checkout -- b.md` is refused for the same effect, so the guard means to catch it, and an agent could write the shorter line after seeing "deleted: b.md" in `git status`. Under the plan's rule that is a literal command the guard passes that drops another session's work. Fix the fact, by also asking git whether the index holds the path, or state the miss here and in the README. Verified: in a throwaway repository with `b.md` committed and then removed, `operand_kind` returned `neither` for `b.md` and `path` for an edited `a.md`, and `git checkout b.md` printed "Updated 1 path from the index"; `no_discard`'s case for a `neither` operand passes. Inferred: an honest agent writes this line. Disposition: fixed: the runner's operand fact now also asks git whether the index holds the path (`git ls-files --error-unmatch`), so a tracked file another session deleted counts as a path and `git checkout gone.txt` is refused; a test on real git (`test_a_tracked_file_another_session_deleted_is_a_path`) and a case. The page says so.
- Not blocking. contradiction. The same bullet: "a reset to a revision, which moves the branch and empties the index". A mixed reset sets the index to that revision's tree, which unstages every change; it does not empty it. `git reset HEAD` moves no branch, and a soft reset keeps the index. The guard refuses each, which is right; only the reason is loose. Say "which unstages every change, and may move the branch". Verified: `no_discard`'s `decide` refuses `git reset HEAD` and `git reset --soft HEAD~1` with the lease held. Inferred: git's reset semantics, from git's documentation, not opened. Disposition: fixed: the page says a reset to a revision "unstages every change and may move the branch", and a reset that names no path "unstages every change". The guard's form is now "reset to a revision", and a soft reset with no operand passes, since it changes nothing.

## Re-check 2

A fresh session at the driver tier re-checked fix round 2 on 2026-11-29, at 2aafe43: the page as `git diff d6f2562 2aafe43 -- docs/decisions/0005-concurrent-sessions-and-the-edit-ledger.md` changes it, judged by the blocking rule of the plan's section "G2 to G4 after Q128". Code read at 2aafe43: `parts/no_discard.py` (`ONE_OPERAND`, `MAIN_ONLY`, the unresolved refusal), `wslib/shell.py` (the reset form and its `--soft` exemption), `wslib/shellfacts.py` (`working_copies`, `operand_kind`). Run: the full before-shell chain on about 140 lines with the lease free and held, at 2aafe43 and at d6f2562, in a main copy with a tracked file and folder deleted; the same with a git that sleeps four seconds on `rev-parse --verify`; git's own reset and checkout in a throwaway repository; each fix reverted in turn; and the five suites, each exit 0. The README's record, Re-check 2, gives the details.

| # | Verdict | Evidence |
|---|---|---|
| Re-check 1, blocking: a deleted tracked file | Settled. | The bullet now says "or of a tracked file the index holds that another session deleted". With the lease held, the full chain refuses `git checkout gone.txt`, `git checkout gonedir` and `git checkout gonedir/x.txt`, each passed at d6f2562; in a throwaway repository git restores both from the index on the same lines. Without the index lookup, the round's test fails. Verified, run. |
| Re-check 1, the reason for a reset | Settled. | The bullet says "unstages every change and may move the branch". `git reset 'HEAD~1'`, `git reset HEAD` and `git reset topic` are refused with the lease held, as "reset to a revision". Verified, run. |

What a fix broke: nothing that misleads an agent into harm. "The refusal says git did not answer" holds: with git slowed past the three-second limit, `git checkout README.md`, `git checkout topic` and `git reset 'HEAD~1'` are each refused with "git did not say in time, or was not asked, whether ... is a revision or a path". Verified, run. One sentence now claims more than the code does:

- R1. Not blocking. contradiction, caused by this round. The first G4 bullet refuses "a `reset` that names no path, which unstages every change". Fix round 2 lets a soft reset with no operand pass, since it changes nothing: the full chain passes `git reset --soft`, `git reset -q --soft` and `git reset --soft --` with the lease held, and refuses `git reset`. The relative clause can be read as the reason, so the sentence is not false, but a reader takes it as every reset with no path. Say "a `reset` that names no path, but for `--soft`". Verified, run. Disposition: fixed: the bullet says "a `reset` that names no path, which unstages every change, but for `git reset --soft`, which changes nothing and passes".

What the first reading missed, or the round added:

- R2. Not blocking. enforcement, code, caused by this round. The `--soft` exemption checks only that `--soft` is present. Git applies the last mode given, so `git reset --soft --mixed` is a mixed reset that unstages every change, and the full chain passes it with the lease held. At d6f2562 it was refused. In a throwaway repository, `git reset --soft --mixed` emptied the staged changes, and `git reset --mixed --soft` kept them. No agent writes both modes while doing its task, so this is not a blocker under the plan's rule. Exempt the call only when `--soft` is the last of `--soft` and `--mixed`. Verified, run. Disposition: fixed in code: the exemption now holds only when `--soft` is the last of `--soft` and `--mixed` given, as git reads them; cases show `git reset --soft --mixed` refused and `git reset --mixed --soft` passing. The README says git reads the last of the two.
