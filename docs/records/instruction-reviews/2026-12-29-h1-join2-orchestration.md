---
kind: record
last-reviewed: 2026-12-29
covers: docs/orchestration.md
reviewed-at: 21d4f8c, with the uncommitted change of the second H1 join's author
---

# Instruction review: docs/orchestration.md

This records the instruction review of orchestration as the second H1 join brings in teach-back's grader and follow-up, for its author.

**In short:** 1 finding, not blocking: 1 contradiction.

## Scope

In scope: the page's change since the base commit `21d4f8c`, which is the first sentence of the paragraph on `python3 ws.py dispatch` under "Fresh context for critics". The rest of the page was read for statements the change makes false.

Read beside it: `AGENTS.md`, `INDEX.md`, the change in `.dispatch/change.diff`, `docs/playbooks/review-orchestrator.md`, the L5 section of the M4 plan, `wslib/templates/teach-back-grader.txt`, the file names in `wslib/templates/`, and `parts/person_only.py`. The other pages the contract and the index link to were not opened.

The folder holds the branch's commit, not the join. `docs/playbooks/teach-back.md`, `ws.py teach-back` and the follow-up's template are not in it. Claims that rest on them are marked inferred. The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "Fresh context for critics", the paragraph on `python3 ws.py dispatch`, "a session an agent starts from one never counts" | Not blocking. The sentence lists every recurring brief, ends with teach-back's two, and then says "a session an agent starts from one never counts". "One" has no clear referent. Read with the list, it says no session an agent dispatches counts, for a review dimension or an instruction review either, which contradicts the rest of the section and the review orchestrator, where an agent starts those sessions and they count. It is meant for teach-back's two alone. Verified: the paragraph, the review orchestrator's steps 6 and 7, and the plan's L5 section, where the person's command dispatches the grader. Suggested: end the list at "teach-back's grader and follow-up", then add "Teach-back's two are sent only by a person's `python3 ws.py teach-back`; an agent does not dispatch them, and a session it starts from either template never counts." | deferred: defect register row "`README.md`, the review mark's row, and `docs/orchestration.md`, "Fresh context for critics": two wordings from slice L5 and its follow-up" |

## Checked with no finding

- step: the sentence gives an agent no command to run. It names `python3 ws.py teach-back` as a person's, and `person_only` refuses an agent's run of it. Verified: `PERSON_ONLY` in `parts/person_only.py`. That the command exists is inferred.
- trigger: the purpose line and the **In short** line are unchanged and still fit. Verified.
- enforcement: the change adds no must or never for an agent. What makes a grader's session count is teach-back's to state, and the README's new row says a pass is written only from the graders' own transcripts. Verified, by reading; the code is inferred.
- placement: the brief belongs in this list, which names each template the dispatch sends. Verified.
- eval-case: the page and its "Delegating" section are unproven, with `prove-by: M4`. Verified.

Also checked: the grader template is at the driver tier, which fits "Review is driver work". Verified: `wslib/templates/teach-back-grader.txt`. The review orchestrator's "The template files" names the grader and not the follow-up in this folder; inferred that main's version names both.
