---
kind: record
last-reviewed: 2026-11-28
covers: docs/decisions/0004-the-hook-contract.md
reviewed-at: b0ba803, with the uncommitted change of the L2 builder
---

# Instruction review: docs/decisions/0004-the-hook-contract.md

This records the instruction review of M4 slice L2's change to decision 0004, the hook contract, for its author and whoever works down it.

**In short:** 2 findings, none blocking: 2 contradiction.

## Scope

In scope: the uncommitted diff against b0ba803 to this page: the `review_gate` row of the exceptions table, and the amendment dated 2026-11-28 for slice L2. The rest of "Decision" was read for the rules a before-shell guard is held to: the allowed imports, "The outward-write guard", and the amendments for Q54 and slice GFIX on lines the parser cannot read.

Code read at b0ba803: `parts/review_gate.py`, the imports of every before-shell part under `parts/`, `parts/no_admin_merge.py`'s reader, `shell.calls` in `wslib/shell.py`. Plan: `docs/plans/m4-fail-closed-guards-review-loop-and-evals.md`, sections "L2: The completion record" and "L3: The review mark and the gate", and criteria 35 and 36. Pages read beside it: `AGENTS.md`, `INDEX.md`, `docs/parts.md` (the `review_gate` row), `README.md` (the limits).

Run: `python3 -m unittest tests.test_core tests.test_not_inherited` passed, which holds the exceptions table to the parts' imports; `python3 ws.py check` exited 0. `decide` of `review_gate` and of `no_admin_merge` was run on 38 command lines. Verified.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | The amendment dated 2026-11-28, M4 slice L2 | Not blocking. It says `review_gate` "reads a command line through `wslib.shell` alone, as the other shell guards do". Of the eight other before-shell parts, only `no_stage_all` and `no_admin_merge` read through `wslib.shell` alone. `git_folder_shell`, `no_force_push`, `no_discard`, `outward_write` and `push_lease` read through `wslib.gitrules`, and `secrets_shell` through `gitrules`, `secretrules` and `shell`. "As `no_admin_merge` and `no_stage_all` do" would be true. Verified: the import lines of each `parts/*.py` whose `EVENT` is `before-shell`. | fixed: the amendment says "as `no_admin_merge` and `no_stage_all` do" (c7f9f3c) |
| 2 | contradiction | Exceptions table, the `review_gate` row; "The outward-write guard", "What it cannot judge it refuses" | Not blocking. The record says of a shell guard that what it cannot judge it refuses, "as the other shell guards do", and the Q54 and GFIX amendments list the guards that refuse a program word the shell expands. `review_gate` refuses neither form itself: it passes `C=claude; $C --resume x`, `{claude,} --resume x` and `$'cl\x61ude' -c`. `no_admin_merge` refuses all three for it, which the part's docstring says for a variable; the page says neither, so the exception is not labelled. The net refusal holds. Verified: both hooks' `decide` run on those lines. | fixed: the row says `review_gate` does not refuse a program word it cannot read, and that `no_admin_merge` refuses those (c7f9f3c) |

## Checked with no finding

- step: the row names a module, `wslib.shell`, that exists, and `review_gate` imports only it and `re`, which the allowed list holds. Verified, read.
- trigger: the amendment is dated and names its slice, as the `decisions` check requires; the check passes. Verified.
- enforcement: "A test reads this table": `tests/test_core.py` passed with the new row, and the row is what lets `review_gate` import `wslib.shell`. The row's "through separators, `sh -c`, `eval` and wrappers" holds: `bash -c "claude -r x"`, `eval "claude --resume x"`, `env claude --resume x`, `sudo claude -c`, `timeout 5 claude -r` and `nohup claude -c` are refused. Verified, run.
- placement: the row gives the module and the reason in one sentence, like the `dispatch_templates` row above it, and the amendment is one line. What the hook refuses stays on the parts page and the README. Verified, read.
- eval-case: a decision record asks no behavior of an agent here; no eval case hashes this page (`ws.py check`'s `eval_record` raised nothing for it). Verified.

## Re-check

A fresh session's reading after the fix round: commit c7f9f3c, the page as `git diff b0ba803 c7f9f3c` changes it, which is the exceptions table's `review_gate` row and the amendment for slice L2. It read `parts/review_gate.py`, the import lines of every `parts/*.py` whose `EVENT` is `before-shell`, and the `review_gate` and `no_admin_merge` entries in `workspace.json`. It ran `decide` of `review_gate` and `no_admin_merge` on 19 command lines, from a script in its scratch folder, and `python3 ws.py check` (exit 0).

| # | Verdict | Evidence |
|---|---|---|
| 1 | Settled. | The amendment now reads "as `no_admin_merge` and `no_stage_all` do". Each of the three imports `re` and `wslib.shell` alone. The other six before-shell parts import `wslib.gitrules`, and `secrets_shell` also imports `secretrules` and `shell`. Verified, read. |
| 2 | Settled. | The row now says `review_gate` does not refuse a program word it cannot read, such as a variable, braces or an ANSI-C escape, and that `no_admin_merge` refuses those for every shell guard. `review_gate` passed `C=claude; $C --resume x`, `{claude,} --resume x` and `$'cl\x61ude' -c`, and `no_admin_merge` refused all three. It also refused `$X status` and `"$HOME/bin/tool" run`, so "for every shell guard" holds for a program other than `gh`. Both parts are entries in `workspace.json`. Verified, run. |

What a fix broke: nothing. The row's "through separators, `sh -c`, `eval` and wrappers" still holds: `bash -c "claude -r x"` is refused. The runners the README says the hook does not read, `find -exec`, `watch`, `script` and `caffeinate`, are not the wrappers this row names, so the two pages agree. Verified, run.

What the first reading missed: nothing found.
