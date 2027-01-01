---
kind: record
last-reviewed: 2026-12-07
covers: docs/decisions/0014-three-tiers-bound-in-one-place.md
reviewed-at: 6e93953, with the uncommitted change of the m4/h author
---

# Instruction review: docs/decisions/0014-three-tiers-bound-in-one-place.md

This records the instruction review of M4 slice H0b's amendment to decision 0014, for its author and readers of the result.

**In short:** 1 finding, blocking: 1 step. The amendment's link names a heading that an instance's eval page does not have, so the `links` check would fail there.

## Scope

In scope: the diff against cec5308 to this page, which is one new paragraph, the amendment of 2026-12-07 at the end of "Decision". The whole page was read for lines the change makes false.

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/orchestration.md`, `docs/layout.md`, `docs/templates/decision-record.md`, `evals/README.md`, `kit/seed/evals-README.md`, `kit/kit.json`, the `tiers`, `eval_record` and `links` entries of `workspace.json`, `parts/links.py`, `parts/handoff_tier.py`, the anchor code in `wslib/markdown.py`, the recording code in `evals/run.py`, `mixed` in `parts/eval_record.py`, the instance test in `tests/test_kit.py`, and this slice's records for orchestration and decision 0006.

The session had no shell. "Verified" below means read in the file named; nothing was run.

Outside the change, and not counted: "Nothing else is enforced", in the bullet "Checked where it is cheap", predates `ws.py dispatch`, which refuses a tier below its template's and sets the binding's model and effort itself. Verified: `wslib/dispatch.py`. This change neither causes that nor touches it.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "Decision", the amendment of 2026-12-07, its link to `evals/README.md#what-runpy-does` | Blocking. The link resolves here and not in an instance. The kit syncs this record as it is, and seeds `evals/README.md` from `kit/seed/evals-README.md`, which has no heading "What run.py does" (verified: `kit/kit.json` and the seed page). The `links` check fails a fragment with no matching heading, and the manifest exempts no such link (verified: `parts/links.py`, `workspace.json`). So `python3 ws.py check` would fail in a new instance, and so would `test_selftest_and_check_pass_in_the_instance`, which expects exit 0 (inferred: neither was run). The `evals/README.md` headings that the other pages the kit syncs link to are all in the seed page (verified, by a search). Link `evals/README.md` with no fragment, as the bullet "One binding" does: both pages say where the model is named. | fixed: the link has no fragment. |

## Checked with no finding

- contradiction: the amendment names what it replaces, the last sentence of "One binding", which stays because an accepted record is frozen. It agrees with orchestration's "The binding" and with the eval page. `run.py` reads the model from the `eval_record` entry, which holds a full id, and has no model of its own to fall back on. Verified, read.
- trigger: the title and the **In short** line sum up the tier binding, which the amendment leaves as it was, so neither needs an edit. The index row for tiers still fits. Verified, read.
- enforcement: "a run on any other model is not recorded" holds: `run_once` raises `WrongModel` before a transcript is written, and `mixed` refuses a gated record made on another model. Verified, read.
- placement: the paragraph has the form the decision record template gives, dated and naming its slice, and sits in the section it amends. How `run.py` works stays on the eval page. Verified, read.
- eval-case: the amendment states what the harness does and asks no new behavior of an agent. Verified, read.
