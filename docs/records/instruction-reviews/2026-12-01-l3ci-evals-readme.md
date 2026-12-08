---
kind: record
last-reviewed: 2026-12-01
covers: evals/README.md
reviewed-at: 8c69637, with the uncommitted change of the m4/l3-ci author
---

# Instruction review: evals/README.md

This records the instruction review of the m4/l3-ci branch's change to the eval page, for its author and whoever works down it.

**In short:** 3 findings, none blocking: 3 contradiction.

## Scope

In scope: the uncommitted diff against 8c69637 to this page, which is the paragraph in "The gate" that begins "The stamp's re-grade, and CI's re-grade step". The whole page was read for lines the change makes stale, the paragraph on `grade.py` in "Run it yourself" among them.

Code read at 8c69637: `.github/workflows/ci.yml`, `wslib/base_grade.py`, `evals/grade.py` (its docstring, `load_hook`, `regrade_records`, `_event_base`, `base_commit`, `base_copy`, `regrade_with_base`), `wslib/runner.py` (`first_push_base`). Pages read beside it: `AGENTS.md`, `README.md` ("Limits"), `docs/changing-the-machinery.md`.

Run: in a scratch clone at 8c69637, `base_grade.py` from an engine unpacked outside the clone, over the clone with `parts/no_stage_all.py` instrumented to print a line when it loads; `grade.base_commit` with `GITHUB_EVENT_PATH` naming a push event whose `before` is forty zeros, then an unknown commit; `git cat-file -e main:wslib/base_grade.py`; `python3 -m unittest -b tests.test_base_grade`, 7 tests OK.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "The gate", the paragraph that begins "The stamp's re-grade" | Not blocking. The paragraph says CI runs the base's copy through `wslib/base_grade.py` "before any of the pull request's code". The step itself runs the pull request's code: the base's `grade.py` loads each hook a case names from the checkout's `parts/`, and that hook imports the checkout's `wslib/shell.py`. The same paragraph says each copy runs "against this tree's hooks and parser", and the README's Limits say this step "loads the hooks the cases name from the pull request's tree ... so a pull request that changes such a hook can steer that step". The page states the guarantee without that exception. Verified, run: with a line appended to the clone's `parts/no_stage_all.py`, `base_grade.py` printed "PR-TREE HOOK CODE RAN" 315 times and then "no difference(s)"; read: `grade.py`'s `load_hook` reads `root / "parts" / f"{name}.py"`, and `base_copy` in `base_grade.py` sets the copy's `__file__` under the checkout. The sentence should say the step starts before any other step runs the pull request's code, and that it grades with the pull request's hooks, as the README says. | fixed: verified by reading `load_hook` in `grade.py` and `base_copy` in `wslib/base_grade.py`. The paragraph now says the step runs before any other step runs the pull request's code, and that it grades with this tree's hooks and parser, so a pull request that changes such a hook can steer it, as the README's Limits say. |
| 2 | contradiction | "The gate", the paragraph that begins "The stamp's re-grade" | Not blocking. The paragraph says that on a pull request that changes `grade.py`, CI "also runs the base's copy through the base commit's own engine, `wslib/base_grade.py`". When the base commit's engine has no `base_grade.py`, the step prints that a person merges the pull request and exits 1, so CI cannot pass. That is so for any pull request based on main until this branch merges, and for a branch stacked on such a base. Verified, read: the third pull-request step of `.github/workflows/ci.yml`; run: `git cat-file -e main:wslib/base_grade.py` fails. The paragraph should name that case and who merges it. | fixed: verified by reading the third pull-request step of `ci.yml`, which exits 0 when `grade.py` is unchanged. The paragraph now says a pull request that changes `grade.py` on a base whose engine has no `wslib/base_grade.py` fails the step and a person merges it, and that one leaving `grade.py` as it is skips the step. |
| 3 | contradiction | "The gate", the paragraph that begins "The stamp's re-grade", its sentence on the base | Not blocking. The sentence says the base is "the merge base with the pull request's base, or the commit before a push, in CI; elsewhere with `origin/main`". On a branch's first push, whose event names forty zeros, and on a force push whose old tip the clone does not hold, `grade.py` in CI falls back to the merge base with `origin/main`. Before this branch, CI ran on a push to main only; it now runs on every pushed branch, so these are everyday cases. Verified, run: `grade.base_commit` in the scratch clone returns ca815a72ee22, the merge base of `origin/main` and 8c69637, for both events; read: `_event_base` drops a base of zeros and `base_commit` then tries `origin/main`. The sentence should say CI also uses `origin/main` when a push names no commit the clone holds. | fixed: verified by reading `_event_base` and `base_commit` in `grade.py`. The sentence now says CI also uses `origin/main` when a push names no commit the clone holds, such as a branch's first push or a force push whose old tip the clone lacks. |

## Checked with no finding

- step: the page's commands, `python3 evals/grade.py --recorded`, `--stamp` and `--base REF`, exist; `base_grade.py`'s call form, `wslib/launch.sh BASE_ENGINE/wslib/base_grade.py ROOT BASE`, matches `ci.yml`. "It judges the runs the base holds and leaves the rest to the step that runs this `grade.py`" matches `judged` in `base_grade.py`, and `tests.test_base_grade` passes. "CI runs that on every push" in "Run it yourself" is now true of every pushed branch. Verified, run and read.
- trigger: the change touches no purpose line, **In short** line or index row. Verified, read.
- enforcement: "that is why `eval_record` holds the rule on `grade.py` itself" now rests on the stamp running the head's copy, which still calls the base's copy from its own code; the README's Limits say the same. Verified, read.
- placement: the paragraph links the README's Limits for the routes past the rule instead of restating them. Verified, read.
- eval-case: the change asks no new behavior of an agent; it describes CI and the stamp. Verified, read.
