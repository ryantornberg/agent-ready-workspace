---
kind: record
last-reviewed: 2026-12-07
covers: docs/changing-the-machinery.md
reviewed-at: 1dcf352, with the uncommitted change of the m4/h author
---

# Instruction review: docs/changing-the-machinery.md

This records the instruction review of M4 slice H0b's change to the machinery page, for its author and whoever works down it.

**In short:** 5 findings, 3 of them blocking: 2 contradiction, 1 step, 1 trigger, 1 enforcement.

## Scope

In scope: the diff against cec5308 to this page. It adds the batch count to the eval row of "What counts as machinery", extends one rule and adds another on batches, and rewrites the trap on a change the eval covers. The rest of the page was read for lines the change makes stale.

Read beside it: `AGENTS.md`, `INDEX.md`, `evals/README.md`, `docs/decisions/0006-what-proven-means.md`, H0b's section of M4's plan, `evals/run.py`, `evals/batch.py`, the diff of `evals/grade.py`, `parts/eval_record.py` with its case names and the expected findings of the cases the rules tag, the test names in `tests/test_m4_h0b.py`, and the machinery list in `workspace.json`. Nothing was run: the session has no shell.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "Traps", the trap on a change the eval covers | Blocking. The trap says a change to a hook a grader runs "needs no run: run the stamp". The last rule of `AGENTS.md`, unchanged in this working copy, says a change to "anything else the eval covers" needs a new eval run on record. The change removes the sentence that told the reader how to read the contract's rule until H0b rewrites it, so the step contradicts the contract with no label. Land the rewritten contract rule in the same commit or before it, or keep the sentence until then. Verified, read. | fixed: the contract's rewritten rule lands in the same commit; it was in the slice's first review. |
| 2 | contradiction | "Traps", the trap on a change the eval covers | Blocking. The trap now says "a new recording needs no stamp" and sends the reader to the eval page's gate section for the detail. That section, unchanged in this working copy, says to stamp after any recording, and that an edit to any covered file fails until every case is run again; it describes no arm recorded alone. The same page's "Run it yourself" commands now fail: `run.py` has no `--model` option, and it refuses a call that names no `--batch`. Update `evals/README.md` in the same commit as this page. Verified, read: `parse` and `build_record` in `evals/run.py`, and `Batch` in `evals/batch.py`. | fixed: `evals/README.md` changes in the same commit; it was in the slice's first review. |
| 3 | step | "Rules", the batch rule; "Traps", the trap on a change the eval covers | Blocking. The page tells the agent to "record the case again" and that a run "starts only inside a batch", but says neither what a batch is nor that it needs a person's yes. In `evals/batch.py` a batch is the runs one yes from the maintainer allows, opened with `--batch NAME --count N`. The command in `eval_record`'s finding has no `--count`, so it fails until a batch is open. An agent reading this page alone could open one with a count of its own and spend the runs with no yes. Say that a batch needs the maintainer's yes with a count, and give the opening command or a link that defines it. The eval page here defines a batch only for the wrappers' selection cases. Verified, read. | fixed: the trap and the rule both say a batch needs the maintainer's yes with a run count, and link the section that defines it. |
| 4 | trigger | "What counts as machinery", the eval row | Not blocking. The row now counts the batch count, `evals/batch.py`, with the harness. The index's chain "Change the eval harness or a grader" lists `run.py`, `grade.py`, `proofkeys.py` and `pool.py`, and not `batch.py`. So `chain_reminder` shows nothing of that chain when an agent edits it. Add the path to the chain while H0b still may change files R3 records, or queue it for the slice that next edits the index. Verified, read. | fixed: the index's chain names `evals/batch.py`, in the same commit. |
| 5 | enforcement | "Rules", the batch rule | Not blocking. The rule is tagged `prose` with no more said, which reads as held by nothing. `run.py` refuses a call with no batch and a run past the count, and `tests/test_m4_h0b.py` holds both, as in `test_every_run_needs_a_batch` and `test_calls_at_once_never_pass_the_count`. The page's row on retiring a part says what refuses it and why the tag is `prose`; do the same here. Say too that the yes itself rests on the agent's word, and that helpers a run starts can still take a batch past its count. Verified, read. | fixed: the row says what `run.py` refuses, why the tag is `prose`, and what rests on the agent's word. |

## Checked with no finding

- placement: the trap's eval detail is shorter than before and links the gate. The batch count belongs in the machinery table, which `evals/*.py` in the manifest's list already covers. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M4`. Verified, read.

The extended rule on one arm's runs is held by its tags: the first case expects the guided arm alone to be asked for, and the other two expect every arm. Verified, read.
