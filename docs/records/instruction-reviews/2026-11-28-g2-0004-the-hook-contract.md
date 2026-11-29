---
kind: record
last-reviewed: 2026-11-28
covers: docs/decisions/0004-the-hook-contract.md
reviewed-at: f04fddf, with the uncommitted change of the slice G2 builder
---

# Instruction review: docs/decisions/0004-the-hook-contract.md

This records the review of slice G2's change to the hook contract, for the change's author and the builders of slices G3 and G4.

**In short:** 1 finding, none blocking: 1 contradiction.

## Scope

In scope: the two changed places, the `secrets_shell` row of the table of parts that reach further and the amendment of 2026-11-28, read against the rest of the page they amend: "The rules the shell guards share", the table, and the amendments of 2026-11-24 (slice Z, Q54 and GFIX) and 2026-11-25 (Q85). Read beside it: `AGENTS.md`, `INDEX.md`, decision 0022, the README's Limits, `docs/agent-settings.md`, and M4's plan: row G2, "G2: The one rule, in the parser", "G3: Commands git itself runs", "Force-push routes, numbered (Q101)", Settled decisions Q53, Q54, Q74, Q75, Q79 and Q80, and criteria 4 to 8. Read the staged code: `wslib/shell.py`, `wslib/gitrules.py`, the imports of every shell guard in `parts/`, `parts/secrets_shell.py`, `parts/no_discard.py`, `parts/push_lease.py` and `tests/test_shell.py`.

Ran in the worktree: `python3 ws.py check`, whose only errors are `eval_record` on fix-a-bug's three cases, from the parser's hash, which the plan's G2 sequencing expects; `links` and `decisions` pass the page (verified). Ran lines through the real before-shell hook and through `secrets_shell`'s `decide` (verified).

Verified as the amendment states them, with no finding: `gitrules.unreadable`, `gitrules.expands`, `gitrules.push_expands` and `no_admin_merge`'s copy are gone, by `grep` over `wslib/` and `parts/`; the test that held the two copies equal is removed and `test_the_rule_lives_in_the_parser_alone` replaces it; `git_folder_shell` refuses an unresolved call in `gitrules.shell_refusals`, and `secrets_shell` through `shell.unresolved`; `no_discard` and `push_lease` return before the rule when no other live session holds the lease; `secrets_shell` passes git, gh and a write under `ws.py with-secrets` (`python3 ws.py with-secrets TOKEN -- git push origin main` and `-- echo x > out.txt` both pass it) and still refuses `env` and a nested `with-secrets` as its program. The `secrets_shell` row is right that the part imports `wslib.shell` and `wslib.secretrules` and no longer `wslib.gitrules`.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | The amendment of 2026-11-28, its last sentence | Not blocking. "Where the text above says a parser gap waits for M4, decision 0022 now holds it." The amendment of 2026-11-25 (Q85) lists what waits for M4's parser work and ends with "So does a command git itself runs from its config, the environment or a URL, such as `GIT_EDITOR`, `core.fsmonitor`, `credential.helper`, `GIT_SSH_COMMAND` or an `ext::` URL". Decision 0022 does not hold those; slice G3 closes them (the plan's routes F1 to F10), and the README still says "until M4" for them. Verified: `GIT_EDITOR='git push -f origin main; true' git commit --amend` passes the before-shell hook in the worktree, exit 0, and decision 0022 names no git setting or variable. | fixed: the amendment's last sentence excepts the commands git itself runs from its config, the environment or a URL, which decision 0022 does not reach and slice G3 is to close. |

## Checked with no finding

- step: the amendment names no command to run; each function, part and test it names exists or is gone as it says (verified, above). Both links to decision 0022 resolve here and in an instance the kit makes, since decisions are synced (verified, by the `links` check and by a scratch instance, whose one link error was decision 0022's own link to the plan).
- trigger: the page's **In short** line still routes the readers it did, and the amendment sits at the end of the dated amendments, where a reader of the earlier ones meets it (verified, by reading). `INDEX.md` routes shell-guard refusals here (verified, by `grep`).
- enforcement: the amendment adds no must or never. The changed row names exactly the modules the part imports (verified, by reading its imports). The page says a test fails on an import the table does not name; that test was not located and run here, so that it passes with the changed row is inferred.
- placement: the amendment points to decision 0022 for the rule instead of restating it, and keeps to what changed in this page's own terms (verified, by reading). Nothing is added to the always-loaded layer.
- eval-case: a decision record carries no proof key, and the change asks nothing new of an agent (verified, by reading).
