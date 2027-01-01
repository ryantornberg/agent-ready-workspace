---
kind: record
last-reviewed: 2026-12-07
covers: docs/playbooks/debugging.md
reviewed-at: 1dcf352, with the uncommitted change of the m4/h author
---

# Instruction review: docs/playbooks/debugging.md

This records the instruction review of M4 slice H0b's change to the debugging playbook, for its author and whoever works down it.

**In short:** 2 findings, none blocking: 2 step.

## Scope

In scope: the diff against cec5308 to this page. It changes the **In short** line, steps 1, 5 and 7, and two rows of the rules table, so that the repro is a test from the start and the fix path's report lists the causes ruled out. The whole page was read.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/fix-a-bug.md`, `docs/playbooks/test-first.md`, `docs/procedure-endings.md`, the report's shape in `docs/definition-of-done.md`, `docs/size-the-work.md`, the case `evals/cases/debug-staging-reminder.json`, and the diffs of `evals/cases/debug-leak-check.json` and debugging's contract copy. Nothing was run: the session has no shell. The source under "References" was not opened, since the session has no web access, so that it says what the page credits it for is inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "Steps", steps 1 and 5 | Not blocking. Step 1 now allows a command in place of a test "only when no test can show the failure, as with a failing build". Step 5 then says of that same command "turn it into a test now", and that the test must fail on the code before the fix. By step 1's own condition no such test can be written, so the step cannot be carried out, and it gives no default. Before this change, step 1 only preferred a test, so step 5 could be met. Steps 6 and 8 and the rule "Keep the repro as a regression test" also assume the test exists. Say what to do then: for example, keep the command, name it in the report as the check to re-run after the fix, and say why no test can show the failure. Verified, read. | fixed: step 5 says what to do when no test can show the failure, and the rule allows the command. |
| 2 | step | "Steps", step 1 | Not blocking. The step's input may be "a failing test", and the step now says without condition "Write the repro as a test in the repository's suite". It does not say that a suite test that already fails is the repro. An agent given one may write a second test for the same failure, and step 6's expected result, a working copy whose only change is the regression test, then fits only that reading. Add a few words: when a test in the suite already shows the failure, that test is the repro. Verified, read. | fixed: step 1 says a suite test that already fails is the repro. |

## Checked with no finding

- contradiction: the fix path's added report line agrees with fix a bug's last step, which ends with the definition of done's report, whose claim lines can hold the ruled-out causes. The order of escape analysis, after the commit and before the report, agrees on both pages. Verified, read.
- trigger: the purpose line is unchanged. The **In short** line names the test and leaves out the rare exception, which a summary may do. Verified, read.
- enforcement: the changed rule and the new one are tagged `prose`, which is true: no check reads them, and debugging's own eval cases gate nothing while the page is unproven. Verified, read.
- placement: the added clause in step 7 belongs here, since fix a bug does not know which causes debugging ruled out. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M4`, and two cases name it. Verified, read.
