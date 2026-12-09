---
kind: record
last-reviewed: 2026-12-01
covers: docs/playbooks/review-orchestrator.md
reviewed-at: 8c69637, with the uncommitted change of the m4/l3-ci author
---

# Instruction review: docs/playbooks/review-orchestrator.md

This records the instruction review of the m4/l3-ci branch's change to the review orchestrator playbook, for its author and whoever works down it.

**In short:** 1 finding, not blocking: 1 contradiction.

## Scope

In scope: the uncommitted diff against 8c69637 to this page, which is one sentence of the paragraph **The gate.** under "The mark". The whole page was read for lines the change makes stale: "Run it in these cases", "The mark" with its order and its table of answers, and the rules table.

Code read at 8c69637: `.github/workflows/ci.yml` (the three pull-request steps), `wslib/mark.py` (`gate`), `wslib/launch.sh`, `wslib/start.py`. Pages read beside it: `AGENTS.md`, `README.md` ("Limits"), `docs/changing-the-machinery.md` (steps 5 and 6).

Run: `mark.gate('.', 'main', '8c69637')` with `publishing` false and true.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "The mark", the paragraph **The gate.** | Not blocking. The paragraph says `ws.py ready` and `ws.py merge` pass a head only when the gate finds it reviewed, "and never when the range changes `.github/workflows/`", then says "CI runs the same gate on each pull request". CI's step runs `ws.py review gate --base B --head H` without `--publishing`, and only with `publishing` does `gate` refuse a range that changes `.github/workflows/`. So CI judges such a range by its mark like any other, and passes it when the head reads reviewed. A reader who takes "the same gate" literally expects CI to fail every workflow pull request. Verified, run: on this branch, whose range changes `.github/workflows/ci.yml`, `gate(..., publishing=False)` refuses for the missing mark, and `gate(..., publishing=True)` refuses for the workflow path; read: `ci.yml`'s gate step passes no `--publishing`. The sentence should say CI runs the gate's mark check, without the workflow refusal that publishing adds. | fixed: verified by reading `gate` in `wslib/mark.py`, which refuses a workflow path only with `publishing`, and the gate step in `ci.yml`, which passes no `--publishing`. The sentence now says CI runs the gate's mark check and does not refuse a range that changes `.github/workflows/`; only publishing and merging do. |

## Checked with no finding

- step: "CI runs the same gate on each pull request, with the base commit's engine, before any step that runs the pull request's own code" matches `ci.yml`: the base's `ws.py` and `wslib/` are unpacked outside the checkout, and `launch.sh` resolves `ws.py` against the engine's own folder through `start.py`, so the checkout's `ws.py` does not run. `gate` reads the machinery list from the base's `workspace.json` and the records from the head through git. Verified, read.
- trigger: the change touches no purpose line, **In short** line or index row. "Run it in these cases" still holds with CI now running on every pushed branch. Verified, read.
- enforcement: the sentence states what CI does and adds no must; the rules table's row on drafts and the mark keeps its real `review_gate` cases. Verified, read.
- placement: the paragraph links the README's limits for a pull request that changes the engine rather than restating them. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M6`. Verified, read.
