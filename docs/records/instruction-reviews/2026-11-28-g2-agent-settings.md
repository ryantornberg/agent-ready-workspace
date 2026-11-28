---
kind: record
last-reviewed: 2026-11-28
covers: docs/agent-settings.md
reviewed-at: f04fddf, with the uncommitted change of the slice G2 builder
---

# Instruction review: docs/agent-settings.md

This records the review of slice G2's change to the agent settings page's `with-secrets` bullet, for the change's author.

**In short:** 1 finding, none blocking: 1 contradiction.

## Scope

In scope: the changed bullet under "Secrets in the shell", read against the whole of that section, "Limits" and "Rules", since a refusal by `secrets_shell` points to the section. Read beside it: `AGENTS.md`, `INDEX.md`, decisions 0004 and 0022 as changed by the same slice, the README's Limits and its `secrets_shell` row, and M4's plan: "G2: The one rule, in the parser", its paragraph on the `with-secrets` wrapper, Settled decision Q53, and criterion 6. Read the staged code: `parts/secrets_shell.py` (`decide`, `_with_secrets_child`, `_child_refusal`), its case file, and `wslib/shell.py`'s reading of the wrapper (`STARTERS`).

Ran in the worktree: `python3 ws.py check`, whose only errors are `eval_record` on fix-a-bug's three cases, from the parser's hash; `links` passes the page (verified). Ran `secrets_shell`'s `decide`, with the manifest's config, and the real before-shell hook on the bullet's claims (verified):

- `python3 ws.py with-secrets TOKEN -- git push origin main` and `-- echo x > out.txt` pass `secrets_shell`, and `-- git push -f origin main` is refused by `no_force_push`, so each guard judges the program as it would on its own.
- `with-secrets $N -- git status` and `with-secrets TOKEN -- {git,} status` are refused as not literal.
- A second `with-secrets` under the first is refused, with the message for a program that runs another.
- `with-secrets TOKEN -- cat .env` is still refused as a read of a secrets file.

The link to decision 0022 resolves here and in an instance the kit makes, since decisions are synced with this page (verified, by a scratch instance whose one link error was decision 0022's own link to the plan). The rules table's three case names exist in `parts/secrets_shell.cases.json` (verified).

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "Secrets in the shell", its opening paragraph | Not blocking. "It refuses two things": an environment dump and a read of a secrets file. Under G2 the hook refuses a third: any line the parser marks unresolved, such as `cat < "$F"`, `trap 'echo hi' EXIT` or `alias g=git`, and its refusal names this section. The page states the rule only for the words of `with-secrets` itself, in the changed bullet. Verified: `decide` calls `shell.unresolved` first, and refuses each of those three lines with "this command cannot be judged", ending with `See docs/agent-settings.md#secrets-in-the-shell`. | fixed: the section's opening says the hook also refuses, as every shell guard does, a command it cannot read under decision 0022, with `cat < "$F"`, an alias and a trap as examples. |

## Checked with no finding

- step: the bullet names no command but `with-secrets NAME ... -- PROGRAM`, whose form the section's example shows; "Run git and gh by their own names where you can" has a default, the program's own sign-in (verified, by reading).
- trigger: `INDEX.md` routes `ws.py with-secrets` and a refused shell read of `.env` here (verified, by `grep`); the bullet's bold line says what changed.
- enforcement: the bullet sets no must or never of its own. The section's rules row on `with-secrets` still holds, by `secrets_shell#with-secrets with a shell is refused` (verified, the case exists and the hook's cases load in `ws.py selftest`).
- placement: the bullet sits in the list on what `with-secrets` does, says what an agent meets there, and links decision 0022 for the rule instead of restating it (verified, by reading). The page is not in the always-loaded layer.
- eval-case: a reference page with no proof key; the change softens "Run git and gh by their own names" to "where you can" and asks no new behavior of an agent (verified, by the diff).
