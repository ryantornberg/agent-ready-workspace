---
kind: record
last-reviewed: 2026-12-01
covers: evals/README.md
reviewed-at: 32f719e, with the uncommitted change of the m4/l3-ci author
---

# Instruction review: evals/README.md

This records the instruction review of the m4/l3-ci branch's second change to the eval page, for its author and whoever works down it.

**In short:** 1 finding, none blocking: 1 contradiction.

## Scope

In scope: the uncommitted diff against 32f719e to this page, the paragraph in "The gate" that begins "The stamp's re-grade, and CI's re-grade step". The whole page was read for lines the change makes stale, the paragraph on `grade.py` in "Run it yourself" and the paragraph on a change to `grade.py` itself among them.

Code read at 32f719e: `.github/workflows/ci.yml` (the base `grade.py` step and the re-grade step), `wslib/base_grade.py` (`held`, `read_records`, `judged`), `evals/grade.py` (its docstring, `load_hook`, `new_since`, `judged_by_base`, `regrade_with_base`), `parts/eval_record.py` (`recorded_since_base`). Pages read beside it: `AGENTS.md`, `README.md` ("Limits").

Run: `python3 -m unittest -b tests.test_base_grade`, 16 tests OK. In a scratch clone at 32f719e, `git mv evals/runs/big-report/bare-1.json evals/runs/big-report/bare-1-renamed.json`, then `grade.new_since(root, "HEAD")` and `base_grade.held(root, "HEAD")`.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "The gate", the paragraph that begins "The stamp's re-grade" | Not blocking. The paragraph says of the stamp's re-grade and CI's re-grade step that "the base's copy judges every run the base already holds". It then says CI's base step judges "by content, under any name or folder". The two passes differ. `grade.py`'s own pass, which the stamp and CI's re-grade step run, finds a run new by its path. So a run the base holds under another name is left to this `grade.py`, and the base's copy does not judge it there. Verified, run: for the renamed transcript, `grade.new_since` returned `['evals/runs/big-report/bare-1-renamed.json']`, and `base_grade.held` returned no new run; read: `new_since` compares with `git show BASE:<same path>`. The README's Limits, in the same change, say so: "for the stamp and `eval_record`, an old transcript under a new name counts as recorded since too". The sentence should say the stamp's pass judges the runs the base holds at the same path, and that only CI's base step finds them by content. | fixed: verified by reading `new_since` in `evals/grade.py` and `held` in `wslib/base_grade.py`. The paragraph now says the stamp's and the re-grade step's pass finds new runs by path, so an old transcript under a new name is left to this `grade.py` there, and that only CI's base step finds runs by content. |

## Checked with no finding

- step: the page's commands, `python3 evals/grade.py --recorded`, `--stamp` and `--base REF`, exist, and `wslib/base_grade.py` is called as `ci.yml` calls it. Verified, read.
- trigger: the change touches no purpose line, **In short** line or index row. Verified, read.
- enforcement: "It judges the runs the base holds, by content, under any name or folder" matches `held` and `judged` in `wslib/base_grade.py`. Verified, run: `test_a_run_the_base_holds_is_judged_under_a_new_name_or_in_a_moved_folder` passes, and the scratch clone gave the same. "It grades with this tree's hooks and parser" is narrower than the README's "the tree's `wslib/` and any module they import", but it points to the README's Limits for the rest. Verified, read.
- placement: the paragraph links the README's Limits for how a pull request can steer the step, and does not restate them. Verified, read.
- eval-case: the change asks no new behavior of an agent; it describes CI and the stamp. Verified, read.
