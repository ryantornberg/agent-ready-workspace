---
kind: record
last-reviewed: 2026-12-08
covers: kit/seed/evals-README.md
reviewed-at: 206b532, with the uncommitted change of the m4/h author
---

# Instruction review: kit/seed/evals-README.md

This records the second instruction review of 2026-12-08 of the kit's seed eval page, for its author and readers of the result.

**In short:** 1 finding, not blocking: 1 step. The added sentence is true, but the page does not say what to do when it applies.

## Scope

In scope: the one sentence added to the first paragraph of "The gate", on runs recorded before the manifest's `building` list named a milestone. The rest of the page was read for statements the change makes false. It was read as an instance gets it, at `evals/README.md`.

Read beside it: `AGENTS.md`, `INDEX.md`, `evals/README.md` as changed, decision 0006, the `workspace.json` rule of `kit/kit.json`, `evals/run.py`, `evals/batch.py`, `parts/eval_record.py`, the names and parts of its milestone cases, and this page's earlier record of 2026-12-08.

The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "The gate", "Runs recorded before the manifest's `building` list named a milestone count as an older milestone's once it names one" | Not blocking. The page says when one arm is enough and gives that command, but never says what an older milestone's runs need instead: every arm again. The kit's own eval page says so in its table and in the sentence before this one; this page has neither. An instance can easily meet this case, since the kit gives it an empty `building` list: it records a case, later names its first milestone, then edits its contract. An agent that reads only this page could ask for a yes to 15 runs and have `--arm guided` refused, when it needs 45. The refusal starts no run, and both it and the `eval_record` finding ask for every arm. Verified: `kit/kit.json`, `_standing` in `evals/run.py` and `_closed` in `parts/eval_record.py`. Suggested: end the sentence with "and then every arm is recorded again, with a yes to its 45 runs". | fixed: the page says one arm alone is then refused, and every arm needs a yes to its 45 runs. |

## Checked with no finding

- contradiction: the sentence matches the kit's own eval page word for word, and matches the check and the runner. With an empty `building` list and runs that name no milestone, one arm alone is still enough, which agrees with "once it names one". Verified: `_closed`, `milestone` and `_standing`, and the two cases on runs recorded before any milestone was named.
- trigger: the **In short** line is unchanged and still true. Verified.
- enforcement: the sentence adds no must or never, and `eval_record` and `run.py` both hold what it says. Verified.
- placement: it follows the one-arm rule it qualifies. Verified.
- eval-case: the page is not a playbook or a how-to, and the check's own cases cover the behavior. Verified: the cases' names and expected findings, read, not run.

Also checked: the kit's own page now also says that a second arm waits for an unfinished one, and that an arm `--finish` left short does not pass. This page says neither, and does not need to: it never names `--finish`, and the runner's refusal of a second arm prints the call to make. Verified: the page, and `_may_start` in `evals/run.py`.
