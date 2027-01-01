---
kind: record
last-reviewed: 2026-12-09
covers: evals/README.md
reviewed-at: 3eaf9b9, with the uncommitted change of the M4 slice H1 author
---

# Instruction review: evals/README.md

This records the instruction review of the eval page as M4 slice H1 records R3 and its re-record R3b, for the author.

**In short:** 4 findings, none blocking: 3 contradiction, 1 step.

## Scope

In scope: the page's change since the base commit `3eaf9b9`, as `.dispatch/change.diff` holds it. That covers "The recorded runs" with its tables and bullets, the new "What changed for this recording", the renamed "What changed for R2", and the stamp sentences in the third paragraph of "The gate". The rest of the page was read for statements the change makes false.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/playbooks/instruction-review.md`, `docs/records/defects.md`, `docs/records/instruction-reviews/2026-12-07-h0b-evals-readme.md`, the front matter of `docs/playbooks/fix-a-bug.md`, `workspace.json` by search, the three stored records `evals/runs/<case>/record.json` (each arm's totals, and each failed guided run), the batch files `evals/runs/batch-R3.json` and `evals/runs/batch-R3b.json`, `run_once`'s pending-file logic in `evals/run.py` (the lines that build `basis`), and `stamp` and `main` in `evals/grade.py`. The other pages the contract and the index link to were not opened.

The session had no shell. Here "verified" means read in the named file, or counted from it by hand. Nothing was run, so the Wilson intervals and the Fisher p-values other than the one below were not recomputed.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "The recorded runs", the opening paragraph | Not blocking. The paragraph opens with "fifteen runs per arm in each case, so 45 per arm in all. The number was set before any run was graded". Later in the same paragraph, the guided arm holds 30 runs in each case. The tables give it 79 of 90, and the last bullet says "thirty for the guided arm". The second 15 guided runs per case were decided after R3's runs were graded, when the arm missed its margin, as the gate allows. So the first two sentences are false of the guided arm as written. Say that each arm's count was set before its runs were graded, at 15 per case, and that the guided arm's second 15 followed the miss. Verified: `runs_per_arm: 15` and `rerecorded: ["guided"]` in each record, the guided totals of 30, and batch R3b's 45 guided runs. | fixed: each count was set before its runs were graded, and the guided arm's second fifteen followed its miss. |
| 2 | contradiction | "The recorded runs", the paragraph that opens "The guided arm passed 37 of 45 in R3", and the bullets "Big-report's guided result…" and "The comparison with R2 is loose" | Not blocking. "R3" names two things. It names the pooled recording: "the seventh recording, R3 of M4", "R3 passes the gate" and "79 of 90". It also names that recording's first batch: "37 of 45 in R3", "R3's 9 of 15 against R2's 13", and "In R2 and R3 … 21 of 21; of the 9 that did not", which counts 30 runs, R2's 15 big-report guided runs and batch R3's 15. A reader who takes "R3" as the pooled recording finds the 9 of 15 and the 30 runs wrong. Call the first batch "batch R3", as the opening paragraph already does with "Batch R3 used 136". Verified: big-report's guided runs 1 to 15 in batch R3 pass 9, and runs 3, 6, 7, 13 and 15 changed `SalesReport`. With R2's 2 runs that did, from the old page's 13 of 15, that makes 7. That the 21 runs saw the alias is inferred: it rests on the defect register's evidence, and R2's transcripts are not in this folder. | fixed: the first batch is called batch R3 wherever it alone is meant. |
| 3 | contradiction | "The recorded runs", "This is the seventh recording" against the paragraph "Earlier recordings are in the git history" | Not blocking. The list names seven earlier recordings: R2, R1, M2's close, M2's slice 0, M1's second, 2026-11-15, and "the first" on 2026-11-14. So this is the eighth, unless the five-run first one is not counted, and the page does not say that. The old text had the same gap: R2 was called the sixth, with six earlier recordings listed. Either count all of them or say that the 2026-11-14 run is not counted. Verified, read. | fixed: the eighth recording, counting the five-run first one. |
| 4 | step | "The gate", the third paragraph, "A stopped recording of every arm has no record yet, so the stamp may pass, and `--resume` is then refused because the grader hash changed" | Not blocking. The change names a state an agent can reach but gives it no next step. `run.py`'s refusal says to start again without `--resume`. That deletes the runs already made and records every arm of the case again. It needs room for those runs in a batch, which may mean a new yes. The page should say so, so an agent asks for the right count, not for the missing runs alone. Verified: `run_once` in `evals/run.py` compares `basis`, which holds `grader_sha256`, with the pending file and refuses with "Start again without --resume". A start with no kept record unlinks every JSON file in the case's folder, the record included. `stamp` in `evals/grade.py` reads only records on disk. | fixed: the page says to start the case again without `--resume`, that every arm is recorded again, and that the batch needs room for them. |

## Checked with no finding

- trigger: the purpose sentence and headings still fit. The index row that leads here names "recording one arm again" and "an eval run or batch refused", which covers the re-record and the refused `--resume`. Verified, read.
- enforcement: the new text adds no must or never. "On the maintainer's yes" rests on the batch rule, which already says `run.py` cannot see the yes. Verified, read.
- placement: the diagnosis of big-report's guided miss sits in "What this does and does not show", next to the result it explains, and links the defect register for the fix, without restating the register's remedy. Verified, read.
- eval-case: the page is not a playbook or how-to, and the change asks no new behavior of an agent. Verified, read.

Also checked, and true: every cell of both tables against the three records; the guided arm's 37 of 45 in batch R3 (9, 14, 14) and 42 of 45 in R3b (13, 14, 15), from the failed guided runs; the 11 guided failures; the margin sums, 42 − 37 = 5 and 84 − 79 = 5 and 80 − 79 = 1; batch R3's 136 runs, with fix-a-bug's `bare-1` refused as `Leak` and made again; R3b's 45; every arm's milestone M4, model `claude-haiku-5-5` and agent version 2.1.340; the alias at line 140 of `INDEX.md`; the defect register's row for the alias, open for slice Z; and the one-sided Fisher p for 9 of 15 against 13 of 15, about 0.107 by hand. Verified, as defined under Scope.
