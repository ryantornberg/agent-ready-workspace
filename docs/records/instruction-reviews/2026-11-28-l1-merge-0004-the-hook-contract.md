---
kind: record
last-reviewed: 2026-11-28
covers: docs/decisions/0004-the-hook-contract.md
reviewed-at: eebacbf
---

# Instruction review: decision 0004, the L1 merge join

This records the review of the pages merge commit eebacbf joined, main at 97ce717 into M4 slice L1 at 9ec4555, for that merge's author.

**In short:** no findings.

One review read the three pages the merge joins together, and wrote one record. A record covers exactly one page, so that record is split into three, one per page, each holding the review's text word for word. This one covers `docs/decisions/0004-the-hook-contract.md`; the others are `2026-11-28-l1-merge-readme.md` and `2026-11-28-l1-merge-parts.md`.

The branch was rebuilt after this review: merge 4f7944e (main at fcdba27) became merge eebacbf (main at 97ce717), both on the pre-merge parent 9ec4555, and 81dc723 left the branch. The three pages are byte-identical at 4f7944e, 81dc723 and eebacbf, so where the text below names 4f7944e or 81dc723, the same pages at eebacbf are meant (verified, `git diff --quiet` of the three pages between each pair).

## Scope

In scope: how the two sides' changes sit together in merge commit 4f7944e (parents 9ec4555, slice L1, and fcdba27, main holding slice H0a; merge base 0426275), and whether either side's text was lost. Each side's text was reviewed on its own branch, in the `2026-11-28-l1-*` and `2026-11-28-h0a-*` records, and is not reviewed again here. The pages are as they were at 4f7944e: `git diff --stat 4f7944e 81dc723` changes no page.

Pages: `README.md`, `docs/decisions/0004-the-hook-contract.md` and `docs/parts.md`, the three guidance pages the merge's combined diff changes. The fourth page the combined diff changes, `docs/records/instruction-reviews/README.md`, is a record, not a guidance page, so no review covers it; it was read for lost text all the same. Verified: `git log --cc --name-only -1 4f7944e` lists the four pages, and the `review_trailer` error names "README.md and 2 more".

What each side brings. Main brings H0a's rewrite of the `no_admin_merge` and `no_stage_all` rows of decision 0004's exceptions table and its amendment dated 2026-11-28; its rewrite of the proven-playbook row of the README's rules table and the new Limits bullet on `evals/grade.py`; its rewrite of the `eval_record` row of the parts table; and eleven `h0a` index rows. L1 brings the `dispatch_templates` row of decision 0004's table and its amendment; the README's dispatch-template row and the Limits bullet "`ws.py dispatch` starts one agent tool: Claude Code"; the parts page's ledger row for `ws.py dispatch` and `ws.py review` and its `dispatch_templates` row; and eight `l1` index rows.

Read: the four pages at each parent, the merge base and the merge; the merge's combined diff, `git show --cc 4f7944e`; decision 0004's exceptions table and amendments in full; the README's rules table and Limits in full; the parts page's ledger and parts tables. Read beside them: `AGENTS.md`; `parts/review_trailer.py` and `wslib/runner.py`'s `list_commits`, for how a merge is judged.

Ran, all in the scratchpad or read only:

- `git merge-file -p` on each page's three versions. The README and the parts page merge with no conflict, and the output is byte for byte the merged page. Decision 0004 gives two conflicts and the index one; each resolution differs from git's output only inside the conflicts.
- For each page and each side, the side's changed lines against the merge base, compared with the merged page's changed lines against the other parent: equal for all four pages and both sides.
- `grep` for conflict markers in the four merged pages: none.
- `python3 ws.py check` at 81dc723: exit 0. `python3 ws.py check --phase ci --changed-from fcdba27`: exit 0. `python3 -m unittest discover -b tests`, which runs `AccessContractTests` on decision 0004's table: 923 tests, OK.
- `python3 ws.py check --commits 0426275..81dc723`: exit 1. The `review_trailer` check fails 4f7944e: it changes three guidance pages and names no review. A merge's own changes are judged in this mode, and this merge resolved two pages by hand. That is a fault in the commit, not in the text, so it is not a finding here. This record is the review it lacks, and the merge must be made again with this record and its trailer for the check to pass.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: In decision 0004, H0a's amendment says the `no_admin_merge` and `no_stage_all` rows put the shared parser in the grader hash. The joined table holds both rows as H0a wrote them, so the amendment still points at true text. L1's `dispatch_templates` row and amendment name `wslib.dispatch_template`, which neither hash covers, and they make no claim about the eval. In the README, H0a's proven-playbook row and `grade.py` bullet, and L1's dispatch row and one-tool bullet, name no common term. In the parts page, H0a's `eval_record` row and L1's two rows are separate rows in separate places. Verified: each joined region read in full, and `grep` of L1's added lines on the three pages for `hash`, `grader`, `stamp`, `re-grade` and `H0b` finds none. That no other sentence on these pages reads differently because of the other side is inferred, from those greps and from reading the regions next to each change.
- lost or duplicated text: In decision 0004's table, the resolution keeps main's `no_admin_merge` row, then L1's `dispatch_templates` row. Of L1's side of that conflict it drops only the old `no_admin_merge` row, which main rewrote. In the amendments, it keeps H0a's paragraph, then L1's, by date and in merge order. The index keeps H0a's eleven rows, then L1's eight, each once. No sentence of either side is cut or repeated. Verified: the per-side comparison above, and the resolved regions read against `git merge-file`'s output.
- step: the join adds no command, path or input. The joined text names `python3 evals/grade.py --recorded --stamp`, `python3 ws.py dispatch` and `python3 ws.py review`, each as its own side wrote it. Verified, read.
- trigger: neither side changed a heading, a purpose line, an **In short** line or a table header on these pages, so the join changes no routing. Verified: the merge's combined diff and both parents' headings.
- enforcement: each row keeps its own side's tag: `eval_record` and `evals/grade.py --recorded` on the proven-playbook row, the `dispatch_templates` check on the dispatch row. The `rules` check and the access-contract test pass on the joined text. Verified: `python3 ws.py check` exit 0, unittest OK.
- placement: each side's text stays where its own review placed it; the join moved nothing. Verified, read.
- eval-case: none of the three pages is a procedure, none carries a proof mark, and the join adds no behavior. Verified, read.
