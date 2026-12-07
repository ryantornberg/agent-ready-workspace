---
kind: record
last-reviewed: 2026-12-01
covers: docs/playbooks/review-orchestrator.md
reviewed-at: 56b471b
---

# Instruction review: docs/playbooks/review-orchestrator.md

This records the review of the review orchestrator as the merge of main into m4/l3-ci joined it, for the branch's author.

**In short:** no findings.

## Scope

In scope: the page at 56b471b, read against both parents. `git diff 56b471b^1 56b471b` on the page shows what main brought: step 7 and "Collecting" judge closing lines once each among a reply's last 12 lines that hold text, in any order; the round's step 4 says a dispatched session gets no session-start notice; the round's step 5 retries each reply the collecting rule refuses; and the three printed templates end with their closing lines. `git diff 56b471b^2 56b471b` on the page shows what the branch brought: the gate paragraph under "The mark" says CI runs the gate's mark check on each pull request with the base commit's engine, before any step that runs the pull request's own code, and that CI does not refuse a range that changes `.github/workflows/`. The rest of the page was read for sentences the two sides now make stale together: the state table, "When it runs", the mark's order, the gate paragraph and the rules table.

Code read at 56b471b: `.github/workflows/ci.yml`, `wslib/mark.py` (the gate and its `.github/workflows/` rule), `wslib/runner.py` (the `review gate` parser and the session-start handling of `WS_DISPATCH`), `wslib/dispatch.py` (`replied`), `wslib/collect.py` (its module notes on the closing-line rule), `wslib/ci.py`. Main's engine at 56b471b^2 was read for a `review gate` subcommand, which it has, so no base a pull request has today predates the gate. Pages read beside it: `AGENTS.md`, `INDEX.md`, `README.md`.

Run: `python3 ws.py check`, exit 0 with one unrelated `eval_record` warning, so `dispatch_templates` finds each printed template equal to its file. `python3 -m unittest -b tests.test_dispatch tests.test_review_collect`, 156 tests, OK. Verified.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: main's closing-line text and the branch's gate text describe different steps and make no claim about each other. Step 7, the round's step 5, "Collecting" and the state table's two rows agree with `dispatch.replied`, which judges a review reply by `collect.judge` under the one last-12-lines rule. The gate paragraph matches `ci.yml`: the gate step runs on `pull_request` only, from the base commit's `ws.py` and `wslib/` unpacked outside the checkout, before the unit tests and every later step. "It does not refuse a range that changes `.github/workflows/`" matches `mark.py`, which refuses that range only when publishing. The round's "no red CI run on main" stays true now that every pushed branch runs CI, since `wslib/ci.py` reads the default branch's runs only. No "until then" or "once it lands" wording is left. Verified, read and run.
- step: every command the page names exists at 56b471b, and `ws.py check` resolves its links. Verified, run.
- trigger: the purpose line and the **In short** line are unchanged by either side. Verified, read.
- enforcement: the rules table is unchanged by either side, and its tags still name cases that exist, as `ws.py check` shows. Verified, run.
- placement: the CI sentences sit in the gate paragraph beside the commands they compare with, and the closing-line rule sits in step 7 and "Collecting", where it was. Neither side repeats the other's text. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M6`. Verified, read.
