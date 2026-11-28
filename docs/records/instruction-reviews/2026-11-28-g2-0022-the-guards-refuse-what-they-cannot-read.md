---
kind: record
last-reviewed: 2026-11-28
covers: docs/decisions/0022-the-guards-refuse-what-they-cannot-read.md
reviewed-at: f04fddf, with the uncommitted change of the slice G2 builder
---

# Instruction review: docs/decisions/0022-the-guards-refuse-what-they-cannot-read.md

This records the review of slice G2's decision record on the guards' one rule, for its author and the builders of G3, G4 and L3.

**In short:** 3 findings, 1 blocking: 1 step, 2 contradiction.

## Scope

In scope: the whole page, which is new and untracked on `m4/g2` at f04fddf. Read beside it: `AGENTS.md`, `INDEX.md`, decision 0004 as changed by the same slice, the README's Limits, `docs/agent-settings.md`, `docs/playbooks/test-first.md`, `kit/kit.json`, and M4's plan: row G2, "G2: The one rule, in the parser", "Force-push routes, numbered (Q101)", Settled decisions Q53, Q54, Q74, Q75, Q79, Q80 and Q114, slice Z, and criteria 4 to 8, 62 and 64. Read the staged code: `wslib/shell.py` (`Word`, `_expands`, `NEVER_RUN`, `INTERPRETERS`, `JUDGED`, `VAR_SETTERS`, `analyze`, `unresolved`), `wslib/gitrules.py` (`shell_refusals`), `parts/secrets_shell.py`, `parts/no_discard.py`, `parts/push_lease.py`, `parts/no_force_push.py`, and `tests/test_shell.py`'s `OneRuleTests`.

Ran in the worktree: `python3 -m unittest tests.test_shell` (186 tests, OK); `python3 ws.py selftest` (passes); `python3 ws.py check`, whose only errors are `eval_record` on fix-a-bug's three cases, from the parser's hash, which the plan's G2 sequencing (H0a first, Q102) expects; `links`, `decisions` and `in_short` pass the page. Ran about 40 of the page's example lines through the real before-shell hook (`wslib/launch.sh hook before-shell --tool claude-code`) and through `shell.unresolved`: each is refused or passes as the page says, `uv run`, `arch $(command -v git)`, `flock -c`, `BASH -c`, `GIT push`, `watch`, `sudo -s $'\0'`, `bash /dev/stdin <<<`, `source <(...)`, `parallel` fed standard input, `g(i)t`, the glob qualifier, the conditional and `read` assignments, `\c`, `trap`, `alias` and `hash -d` among them (verified). Counted the 1,401 distinct commands stored under `evals/runs/`: none is unresolved at the tip, which agrees with "no stored eval command that the rule newly refuses" (verified for the rule; refusals by other guard logic were not compared with main). The "ten it no longer refuses" was not re-measured (inferred, from the page).

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "Context", the link to M4's plan at "Force-push routes, numbered (Q101)" | Blocking. The page links `../plans/m4-fail-closed-guards-review-loop-and-evals.md#force-push-routes-numbered-q101`. `kit/kit.json` classes `docs/plans/` as `never` and the rest of `docs/` as `synced`, so every instance the kit makes gets this page without the plan, and `python3 ws.py check` there fails on the link. Verified: built a scratch repository from the worktree's files plus this page, ran `kit.adopt` into a scratch instance, and `python3 ws.py check` in it reported one error, `link to missing file` for this link. Once the page is committed, `tests/test_kit.py`'s `test_selftest_and_check_pass_in_the_instance` fails the same way, so CI fails (inferred, from the same check; slice L0's commit 8ffceb9 met the same failure in decision 0021 and named the plan in plain text instead). No other decision record links a plan (verified, by `grep`). | fixed: the Context names the plan's table "Force-push routes, numbered" in plain text, with no link, as decision 0021 does. |
| 2 | contradiction | **In short**; "Decision", "Which words decide" | Not blocking. The page says every shell guard but `no_stage_all` refuses an unresolved command, with no other exception. `no_discard` and `push_lease` return before they read the rule when no other live session holds the lease (`decide` in each, the `QUIET` test before `gitrules.unresolved`), and decision 0004's amendment of 2026-11-28 says so. The exception is not labelled here. The line is refused anyway, since `git_folder_shell` refuses every unresolved call at all times through `gitrules.shell_refusals` (verified, by reading the code and by the hook refusing each unresolved line with `git_folder_shell` and no lease held). | fixed: the In short line and "Which words decide" say that `no_discard` and `push_lease` refuse it only while another live session holds the lease, and that `git_folder_shell` refuses it at all times. |
| 3 | contradiction | "Options rejected", "Reading every variable as unknown" | Not blocking. The item says reading every variable as unknown "would refuse the temporary-folder idioms the test-first page teaches". `docs/playbooks/test-first.md` holds no `TMPDIR`, `mktemp`, `tmp` or `git show HEAD:`, and no page under `docs/` or `plugin/`, plans and records aside, teaches such an idiom (verified, by `grep`). The plan's G2 names "the test-first idiom" as one it expects, so the line may describe the plan's intent rather than the page (inferred). | fixed: the item names the idiom itself, `D="$TMPDIR/old" && ... > "$D/x.py"`, as one M4's plan says must pass, and no longer names the test-first page. |

## Checked with no finding

- trigger: the title and the **In short** line state the decision, and `in_short` passes (verified). `INDEX.md` has no row for decision 0022, and its row "A command refused because it cannot be judged" routes only to changing the machinery (verified, by `grep`). The plan's slice Z adds an `INDEX.md` row for each new page, in a batch because the eval covers the index, so the missing row is deferred by the plan, not a defect of this page (verified, the plan's text; that Z will also re-route the existing row is inferred).
- enforcement: the page sets no must or never of its own. That later slices change the lists only in `wslib/shell.py` is held by `OneRuleTests.test_the_rule_lives_in_the_parser_alone`, which passes (verified). The `decisions` check holds the record's shape and passes (verified).
- placement: the page says why and what was given up; the ways round sit in the README's Limits, which the page names rather than copies in full (verified, by reading both). Nothing is added to the always-loaded layer (verified).
- eval-case: a decision record carries no proof key, and the page asks nothing of an agent beyond writing literal words, which the guards' hook cases hold: each route row the page names, F11 to F19, F28, F30, F31, F33 and F34, has at least one case named for it in the parts' case files (verified, by `grep` on the case names).

## Re-check

A fresh driver session's reading after the fix round, commit `02346d5` on `m4/g2` plus the uncommitted edit of this page, read against `wslib/shell.py` at the same tip.

| # | Verdict | Evidence |
|---|---|---|
| 1 | Fix holds. | The page carries no markdown link to a plan; "Context" names the table "Force-push routes, numbered" in M4's hand-off plan in plain text (verified, by `grep` for `plans/m4` finding nothing and by reading the paragraph). |
| 2 | Fix holds. | The **In short** line and "Which words decide" state that `no_discard` and `push_lease` refuse an unresolved command only while another live session holds the lease, and that `git_folder_shell` refuses it at all times (verified, by reading). |
| 3 | Fix holds. | "Options rejected" names the idiom `D="$TMPDIR/old" && ... > "$D/x.py"` as one M4's plan says must pass, with no reference to the test-first page (verified, by reading). |

**What a fix broke:** nothing. `python3 ws.py selftest`, `python3 ws.py check`, `python3 -m unittest -b tests.test_shell` (186 tests) and `python3 tests/hook_cases.py` (94 cases) all pass at the tip (verified).

**What the first reading missed.** "What the parser reads that it did not", the bullet "A variable the line sets is read with its value", states two readings that `wslib/shell.py` does not match, found by Job 1 of this re-check:

- Not blocking as a page finding; the underlying code defect is blocking (reported to the plan's owner under Job 1). The page says a value set after `&&` "is unknown after it [the chain]". The code keeps it known when the same name was set unconditionally before the chain, because `walk_chain` builds the post-chain poison set as a delta of `touched` and a name already touched is missed. So `B=main; false && B=feature; git push -f origin $B` resolves the refspec to `feature` and passes, though both bash 3.2 and zsh 5.9 keep `B=main` and rewrite main by force (verified: `shell.analyze` returns `push -f origin feature`; a scratch repo with a local bare remote took a forced update of main). The page's claim is stricter than the code, so a reader is not led to act unsafely; the contradiction is that the page over-states the guard's strictness, and the fix belongs in the code, not the page.
- Not a page finding; a blocking code defect (Job 1). The page says `readonly ... with no option set only the names they are given`, which the code implements faithfully. The reading is itself unsound: the shell keeps a readonly variable's prior value when a later assignment is rejected, so `readonly B=main; B=feature; git push -f origin $B` (and the `export`/`declare` and bash-absent-setter forms `local`/`integer`/`private`) resolve the refspec to `feature` and pass, though the shell rewrites main by force (verified in a scratch repo). Page and code agree, so this is not a contradiction on the page; it is a soundness gap in the rule as built.
