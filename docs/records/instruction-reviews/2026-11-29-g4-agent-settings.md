---
kind: record
last-reviewed: 2026-11-29
covers: docs/agent-settings.md
reviewed-at: e27280d, with the uncommitted change of the G4 builder
---

# Instruction review: docs/agent-settings.md

This records the instruction review of M4 slice G4's change to the agent settings page, for its author and whoever works down it.

**In short:** 2 findings, none blocking: 1 trigger, 1 enforcement.

## Scope

In scope: the uncommitted diff against e27280d to this page: "Secrets in the shell", where the hook now refuses three things, the environment-dump bullet's thread environ and indirect expansion, the relative read after a `cd`, and the new bullet on commands that print a stored credential. The rest of the page was read for statements the change makes stale: the **In short** line, "Limits" and "Rules".

Code read at e27280d: `parts/secrets_shell.py` and its G4 cases, `wslib/secretrules.py`'s use there, and `workspace.json`'s `secrets_shell` entry. Plan: section "G4: Guard gaps outside the parser", its secret-reads item, and "G2 to G4 after Q128". Pages read beside it: `AGENTS.md`, `INDEX.md`, decision 0022, decision 0004, `README.md` (the secrets row and the `secrets_shell` bullet), `docs/parts.md` (the `secrets_shell` row).

Run: `secrets_shell`'s `decide` on 35 lines, with the config of its own G4 cases, and the full before-shell chain in the worktree on `gh auth token` and `cd ~/.ssh && cat id_ed25519`. `tests.test_secrets` passed, and `python3 ws.py check` exited 0. Verified.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | trigger | **In short** | Not blocking. The line still says the hook refuses environment dumps and reads of the secrets files. The section now says it refuses three things, the third a command that prints a stored credential, such as `gh auth token`. A reader whose `gh auth token` or `security find-generic-password` was refused is not told this page explains it. Add the third to the line. Verified, read. | fixed: the **In short** line names commands that print a stored credential, such as `gh auth token`. |
| 2 | enforcement | "Secrets in the shell", the relative-read sentence and the stored-credential bullet; "Limits"; "Rules" | Not blocking. The new refusal has no row in "Rules", whose secrets row names only dumps and secrets-file reads, though G4 gave it cases, such as `secrets_shell#gh auth token prints gh's token and is refused (M4 slice G4)`. Its misses are not under "Limits", which the README links to for them. Another store's command passes, such as `pass show`, `secret-tool lookup` or `op read`. A `cd` the parser does not follow passes too, such as `\cd ~/.ssh && cat id_ed25519`; the README names both. Here, the relative-read sentence says without condition that a path is joined to the folder the `cd` entered. The bullet also names `security export`, which no case covers. Verified: `decide` refuses `security export -k login.keychain` and passes `pass show github`, `secret-tool lookup x y`, `op read op://vault/item/field` and `\cd ~/.ssh && cat id_ed25519`; the part's cases read. | fixed: "Rules" gains a row for the credential commands, with three cases; "Limits" names another store's command (`pass show`, `secret-tool lookup`, `op read`) and a `cd` the parser does not follow; the relative-read sentence says "a `cd` the parser follows"; a case now covers `security export`. |

## Checked with no finding

- contradiction: each line the section names behaves as it says. `gh auth token`, `gh auth status --show-token`, `-t` and `--show-token=false`, `git credential fill`, `git credential-osxkeychain get`, `security find-generic-password`, `find-internet-password` and `dump-keychain`, `cat /proc/1/task/2/environ`, `echo "${!v}"`, `echo "${(P)v}"`, the `compgen -v` loop, `cd ~/.ssh && cat id_ed25519` and `cd secrets && cat key.txt` are refused. `gh auth status`, `git credential approve`, `security list-keychains`, `cd ~/.ssh && ls`, `echo "${!arr[@]}"` and `grep -n '.env' .gitignore` pass. The page agrees with the README's secrets row and with `docs/parts.md`. Verified, run.
- step: the way round the new bullet gives, `python3 ws.py with-secrets NAME -- PROGRAM`, passes the full chain for `npm publish`. Verified, run.
- placement: the three refusals sit in the section on the shell, the limits in "Limits" and in the README's bullet; the gap is finding 2. Verified, read.
- eval-case: a reference page; each behavior it names is the hook's, with cases, not asked of an agent's judgment, and `ws.py check`'s `eval_record` raised nothing for this page. Verified.

## Re-check

A fresh session at the driver tier re-checked the fix round on 2026-11-29, at d6f2562: the page as `git diff e27280d d6f2562 -- docs/agent-settings.md` changes it, judged by the blocking rule of the plan's section "G2 to G4 after Q128". Code read at d6f2562: `parts/secrets_shell.py` and its cases, and `wslib/shell.py`'s `pattern_index`, which fix round 1 made `secrets_shell` use in place of its own copy. Run: the full before-shell chain in the G4 worktree on the section's example lines, the Limits' passing lines and the pattern lines; `tests.test_secrets` among the G4 test files (278 tests, OK).

| # | Verdict | Evidence |
|---|---|---|
| 1 | Settled. | The **In short** line names "commands that print a stored credential, such as `gh auth token`". Verified, read. |
| 2 | Settled. | "Rules" has a row for the credential commands, and its three tags name cases that exist and refuse: `gh auth token`, `git credential fill` and `security export -k login.keychain ...`. "Limits" names another store's command and a `cd` the parser does not follow: `pass show github`, `secret-tool lookup x y`, `op read op://vault/item/field` and `\cd ~/.ssh && cat id_ed25519` pass the full chain, and `cd ~/.ssh && cat id_ed25519` and `security export -k login.keychain` are refused. The relative-read sentence says "a `cd` the parser follows". Verified, read and run. |

What a fix broke: nothing found. The shared `pattern_index` keeps "The first word after `grep`, `rg`, `sed` or `awk` is a pattern" true: `rg -n '.env' .gitignore`, `awk '/.env/' .gitignore` and `grep -n '.env' .gitignore` pass, and `grep TOKEN .env` and `grep -e TOKEN .env` are refused. Verified, run.

What the first reading missed: nothing found. One side note, not a page fault: in the full chain `gh auth token` is refused by `outward_write` before `secrets_shell` runs, with a message that calls it a write naming no repository. The page's claim, that the secrets hook refuses it, holds by that hook's own case. Verified, run.
