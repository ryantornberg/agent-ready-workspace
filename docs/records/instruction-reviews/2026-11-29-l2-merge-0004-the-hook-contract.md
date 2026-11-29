---
kind: record
last-reviewed: 2026-11-29
covers: docs/decisions/0004-the-hook-contract.md
reviewed-at: 6bdea68, with the uncommitted merge of main at fed84c5
---

# Instruction review: docs/decisions/0004-the-hook-contract.md, the L2 merge join

This records the review of how the merge of main into M4 slice L2 joins decision 0004, the hook contract, for that merge's author.

**In short:** 1 finding, not blocking: 1 contradiction.

One review read the two guidance pages the merge joins, and wrote one record per page. This one covers `docs/decisions/0004-the-hook-contract.md`; the other is `2026-11-29-l2-merge-readme.md`.

## Scope

In scope: how the two sides' changes sit together in the staged merge, and whether either side's text was lost, invented or made false by the other side. The merge is staged and not committed in the worktree of branch `m4/l2`. Its parents are 6bdea68, slice L2's head, and fed84c5, main holding slice G2. The merge base is 23fa507. Each side's text was reviewed on its own branch, in the `2026-11-28-l2-*` and `2026-11-28-g2-*` records, and is not reviewed again here.

What each side brings to this page. L2 brings the `review_gate` row of the exceptions table and the amendment dated 2026-11-28 for slice L2. G2 brings the rewrite of the `secrets_shell` row, which now names `shell.unresolved` and no longer `wslib.gitrules`, and the amendment dated 2026-11-28 for slice G2, which says decision 0022 replaces the M3 stopgaps and that "the copy `no_admin_merge` held" is gone.

The two record files the merge resolved by hand were read for lost rows, though no review covers a record. `docs/records/defects.md` keeps main's G2 row on the shell guards' class "What the guards do not try to stop", then L2's row on `wslib/collect.py`'s `state`, each once. `docs/records/instruction-reviews/README.md` keeps, in its one conflict, L2's five `2026-11-28-l2-*` rows, then main's two `2026-11-29-g2-merge-*` rows, each once; main's four `2026-11-28-g2-*` rows merged without a conflict. Verified: for each file, every line each side added against the merge base is in the staged file, no staged line is in neither parent, no table row is doubled, no conflict marker remains, and the staged file differs from `git merge-file -p`'s output only by the three marker lines of its one conflict.

Read: the page at the merge base, at each parent and as staged; both sides' diffs from the merge base; decision 0022 in full; `parts/review_gate.py`; `parts/no_admin_merge.py`'s `decide` and `_unresolved`; `shell.calls` and the parser's lists in `wslib/shell.py`. Read beside them: `AGENTS.md`, `docs/playbooks/instruction-review.md`, and L2's own record of this page, `2026-11-28-l2-0004-the-hook-contract.md`, whose finding 2 is what wrote the `review_gate` row's last sentence.

Ran, in the scratchpad or read only:

- `git merge-file -p` on the page's three versions: exit 0, no conflict, and its output is byte for byte the staged page and the worktree's page.
- For each side, every line it added against the merge base is in the staged page; no line either side removed is back; no staged line is in neither parent; no conflict marker. Of L2's 3 added lines and main's 2, none is missing; main's one removed line, the old `secrets_shell` row, is gone.
- `review_gate.decide`, `no_admin_merge.decide`, `secrets_shell.decide` and the merged tree's before-shell chain, through `wslib/launch.sh hook before-shell`, on 17 resume lines.
- `python3 ws.py check` on the merged tree: exit 0, before and after these records were added. `python3 -m unittest discover -b tests` on the merged tree, which runs the access-contract test on this page's table: 1016 tests, 1 failure, 3 skipped. The failure was `RepositoryTests.test_this_repository_passes_its_own_checks`, whose `review_index` check found the README's join record before its index row was written, as the suite ran while the records were being written. Re-run with both rows in place, with `AccessContractTests`: 3 tests, OK.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | Exceptions table, the `review_gate` row; the amendment dated 2026-11-28, M4 slice G2 | Not blocking. L2's row says `review_gate` "does not refuse a program word it cannot read ... `no_admin_merge` refuses those for every shell guard, so the line is still refused". That reason is M3's arrangement, which G2's amendment on the same page retires: the copy `no_admin_merge` held is gone, and each shell guard now refuses an unresolved call itself, through the parser's one rule in decision 0022. After the join the row names no rule it is an exception to, and decision 0022 says every shell guard but `no_stage_all` takes it. The effect the row states still holds. Verified: `review_gate.decide` passes `"$C" --resume abc`, `{claude,} --resume abc` and `$'\x63laude' --resume abc`; `no_admin_merge.decide` and `secrets_shell.decide` refuse all three; the merged chain refuses all three, by `git_folder_shell` first. Fix: say the row reads `shell.calls`, the parser's first layer, as `no_stage_all` does, and so does not take decision 0022's rule; every other shell guard refuses a word that is not literal, so the line is still refused. | fixed: the row says `review_gate` reads `shell.calls` as `no_stage_all` does, does not take decision 0022's rule, and that the other shell guards refuse any word that is not literal; the blank line between the H0a and G2 amendments is added |

## Checked with no finding

- lost or invented text: none, by the three-way check and the per-side line comparison above (verified).
- contradiction, other than finding 1: L2's amendment says `review_gate` reads "through `wslib.shell` alone, as `no_admin_merge` and `no_stage_all` do". After G2, `no_admin_merge` still imports `wslib.shell` alone, and `review_gate` imports only `re` and `wslib.shell` (verified, read). G2's `secrets_shell` row and amendment name no other part's import, and G2's amendment makes no claim about the set of shell guards that `review_gate` breaks, other than the one in finding 1 (verified, read). The `review_gate` row's "through separators, `sh -c`, `eval` and wrappers" holds on the narrowed parser: `nice claude --continue` and `sh -c 'claude -c'` are refused by `review_gate` (verified).
- step: the join adds no command, path or input (verified, read).
- trigger: neither side changed a heading, the purpose line or the **In short** line (verified, both diffs).
- enforcement: the table is held to the parts' imports by `AccessContractTests` in `tests/test_core.py`, which passes on the joined page (verified, the re-run above). The `decisions` check passes on the joined amendments, each dated (verified: `python3 ws.py check` exit 0).
- placement: L2's row sits after the `dispatch_templates` row and its amendment after L1's, as L2's own review placed them; G2's text replaces lines in place. Amendments now run H0a, G2, L1, L2, all dated 2026-11-28, which the merge order gives (verified, read). The H0a and G2 amendments have no blank line between them, so they render as one paragraph; that is main's text at fed84c5, not the join's, and is outside this review (verified, `git show fed84c5:docs/decisions/0004-the-hook-contract.md`).
- eval-case: a decision record asks no behavior of an agent, and the join adds none (verified, read).
