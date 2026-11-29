---
kind: record
last-reviewed: 2026-11-29
covers: README.md
reviewed-at: 6bdea68, with the uncommitted merge of main at fed84c5
---

# Instruction review: README.md, the L2 merge join

This records the review of how the merge of main into M4 slice L2 joins the README, for that merge's author.

**In short:** 1 finding, not blocking: 1 contradiction.

One review read the two guidance pages the merge joins, and wrote one record per page. This one covers `README.md`; the other is `2026-11-29-l2-merge-0004-the-hook-contract.md`.

## Scope

In scope: how the two sides' changes sit together in the staged merge, and whether either side's text was lost, invented or made false by the other side. The merge is staged and not committed in the worktree of branch `m4/l2`. Its parents are 6bdea68, slice L2's head, and fed84c5, main holding slice G2. The merge base is 23fa507. Each side's text was reviewed on its own branch, in the `2026-11-28-l2-*` and `2026-11-28-g2-*` records, and is not reviewed again here.

What each side brings to this page. L2 brings the rules-table row on a review dimension's completion, judged by `python3 ws.py review collect` and the `review_gate` hook, and three Limits bullets: the collector trusts the transcript files, a new branch name with a rewrite can drop earlier rows, and `review_gate` refuses every resume. G2 brings the rewrite of the `secrets_shell` rules row for `with-secrets` read as a wrapper; the rewrite of the `direct_push` and `no_admin_merge`, `no_force_push`, `outward_write` and `git_folder_shell` bullets to point at the one rule; and four bullets in place of the two M3 bullets on lines the parser misreads: "Every shell guard refuses a command it cannot read, under one rule", "The rule refuses some harmless lines", "The shell guards catch mistakes" and "What the rule does not reach".

Read: the page at the merge base, at each parent and as staged; both sides' diffs from the merge base; decision 0022 in full; `parts/review_gate.py`; `shell.calls`, the parser's lists `NEVER_RUN`, `INTERPRETERS`, `JUDGED` and `READ` in `wslib/shell.py`; `parts/no_admin_merge.py`'s `decide`. Read beside them: `AGENTS.md`, `docs/playbooks/instruction-review.md`, and the L2 record of decision 0004, `2026-11-28-l2-0004-the-hook-contract.md`.

Ran, in the scratchpad or read only:

- `git merge-file -p` on the page's three versions: exit 0, no conflict, and its output is byte for byte the staged page and the worktree's page.
- For each side, every line it added against the merge base is in the staged page; no line either side removed is back; no staged line is in neither parent; no conflict marker. Of L2's 4 added lines and main's 9, none is missing.
- The merged tree's before-shell hooks, through `wslib/launch.sh hook before-shell`, and `review_gate.decide` alone, on 17 resume lines and on the 6 `ws.py review` and `ws.py dispatch` forms the pages name.
- `python3 ws.py check` on the merged tree: exit 0, before and after these records were added. `python3 -m unittest discover -b tests` on the merged tree: 1016 tests, 1 failure, 3 skipped. The failure was `RepositoryTests.test_this_repository_passes_its_own_checks`, whose `review_index` check found this record before its index row was written, as the suite ran while the records were being written. Re-run with both rows in place, with `AccessContractTests`: 3 tests, OK.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | Limits, the bullet "Every shell guard refuses a command it cannot read, under one rule", beside the bullet "`review_gate` refuses every resume" | Not blocking. G2's bullet says "Every shell guard but `no_stage_all` refuses a command when a word that decides what runs ... is not literal", and closes by naming `no_stage_all` as the one guard that does not take the rule. After the join the page also holds L2's `review_gate`, a before-shell guard that does not take it: it reads `shell.calls`, the parser's first layer, which decision 0022 leaves as it was. So `review_gate` is a second, unlabelled exception. The effect holds: each line is still refused, by the other shell guards. Verified: `review_gate.decide` passes `"$C" --resume abc`, `{claude,} --resume abc` and `$'\x63laude' --resume abc`; the merged hook chain refuses all three, by `git_folder_shell` first, and `no_admin_merge.decide` and `secrets_shell.decide` refuse each too. The others' refusal covers only a word that is not literal. The same bullet says a quoted argument of a program the parser does not read is judged as a command line, "so `flock /tmp/l -c '...'` and `man -P '...' ls` are judged", and a reader may take that to cover a resume; `flock /tmp/l -c 'claude --resume abc'` and `uv run claude --resume abc` pass the whole merged chain (verified), as L2's bullet says of "a runner it does not read". Fix: name `review_gate` beside `no_stage_all` in that bullet, as a guard that does not take the rule, whose non-literal words the other guards refuse and whose runner forms the Limits bullet on `review_gate` names. | fixed: the bullet names `review_gate` beside `no_stage_all` as reading `shell.calls` and not taking decision 0022's rule, and says a resume through a runner the parser does not read passes |

## Checked with no finding

- lost or invented text: none, by the three-way check and the per-side line comparison above (verified).
- contradiction, other than finding 1: L2's `review_gate` bullet says it does not see a resume through `npx`, `Claude`, a script, `find -exec`, `watch`, `script`, `caffeinate`, `-pr<id>` or `codex fork`. G2's parser now reads more runners, and matches the judged programs' names whatever their case, but `claude` and `codex` are not on its `JUDGED` list and `review_gate` reads the first layer, so each of those still passes on the merged tree, and L2's list stays true (verified: the 8 forms of it that were run, `caffeinate`, `script`, `watch`, `find -exec`, `npx`, `Claude`, `-pr123` and `codex fork`, each pass `review_gate` and the whole chain). L2's sentence "It reads the command line for accidents, not for a deliberate way round it" agrees with G2's "The shell guards catch mistakes, not a line built to get past them" (verified, read). The `ws.py review collect`, `round`, `status` and `dispatch ... --input "..."` forms L2's text sends an agent to pass the merged hooks (verified, 6 probe lines). G2's "under the one rule below" and "above" still point the right way: L2's bullets sit before G2's `direct_push` bullet, so the join moved none of G2's bullets relative to the rule bullet (verified: bullet line order in the staged page).
- step: the join adds no command, path or input; each command on the page is as its own side wrote it (verified, read).
- trigger: neither side changed a heading, purpose line or **In short** line on the page (verified, both diffs).
- enforcement: L2's rules row keeps its tags, `python3 ws.py review collect`, `tests/test_review_collect.py` and the `review_gate` hook; G2's `secrets_shell` row keeps `secrets_shell` hook and `ws.py with-secrets`. The `rules` check passes on the joined page (verified: `python3 ws.py check` exit 0).
- placement: each side's text stays where its own review placed it, L2's rows and bullets in the rules table and Limits, G2's in Limits (verified, read).
- eval-case: the page is not a procedure and carries no proof mark, and the join adds no behavior (verified, read).
