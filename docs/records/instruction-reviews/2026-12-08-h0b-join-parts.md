---
kind: record
last-reviewed: 2026-12-08
covers: docs/parts.md
reviewed-at: 9ad1400, with the uncommitted change of the m4/h author
---

# Instruction review: docs/parts.md

This records the instruction review of the parts page as slice H0b joins it with main, for its author and readers of the result.

**In short:** no findings: 0 in each of the six classes.

## Scope

In scope: the page's change since the base commit `ea5fdb1`: the `building` row of "The manifest", and the `proof` and `eval_record` rows of "The parts here". The sections from "The cold-clone job" to the first half of "The parts here" were read for statements the change makes false. The rest of the page was not read, only searched for lines on the eval, the stamp, milestones and the lifecycle map.

Read beside it: `AGENTS.md`, `INDEX.md`, `evals/README.md`, `docs/changing-the-machinery.md`, the diff of decision 0006, `parts/eval_record.py`, `parts/proof.py` in part, `evals/run.py` in part, `workspace.json`, and this page's round 2 record of 2026-12-08. The other pages the contract and the index link to were not opened.

The session had no shell. "Verified" below means read in the file named; nothing was run.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the `eval_record` row agrees with the eval page's "The gate" and the README's row on when one arm, or every arm, is asked for. The `building` row agrees with the three readers it names. Verified: `_closed` and `_building` in `parts/eval_record.py`, `milestone` in `evals/run.py`, and `_signed_off_building` in `parts/proof.py`.
- step: the one command in the changed rows, the stamp, exists as written. Verified: `main` in `evals/grade.py`.
- trigger: the index sends a reader here for a finding named by its part, and each row still opens with the part's name. Verified.
- enforcement: each refusal the changed rows state is in the code: a file the arms share, another model, differing milestones, no grader hash, and a page or section marked proven anywhere under `docs/` with no case. Differing versions of the agent tool give a warning, as the row says. A proof key on a page that is neither a playbook nor a how-to fails. Verified: `run`, `stale`, `mixed` and `unlike_versions` in `parts/eval_record.py`, and `_out_of_place` in `parts/proof.py`.
- placement: what a check refuses belongs in this table, and the detail stays on the eval page. Verified.
- eval-case: the page is marked unproven with `prove-by: M4`, and the change asks no new behavior of an agent. Verified.

Also checked: the join keeps main's `lifecycle_map` row. The part itself is on main and not in this folder, so that row was not compared with its code.
