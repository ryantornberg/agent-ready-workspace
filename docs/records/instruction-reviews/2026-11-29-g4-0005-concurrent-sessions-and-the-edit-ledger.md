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
