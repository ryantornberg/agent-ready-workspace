---
kind: record
last-reviewed: 2026-12-08
covers: README.md
reviewed-at: 12480c4, with the uncommitted change of the M4 slice L5 author
---

# Instruction review: README.md

This records the instruction review of the README's limit on what a teach-back mark shows, for the slice's author.

**In short:** no findings.

## Scope

In scope: the uncommitted diff against 12480c4 to this page, in `.dispatch/change.diff`. It changes one sentence of the bullet on the teach-back mark under "Limits": the mark also stays when the branch holds another plan nobody explained. The rest of "Limits", and the rows of "What is checked, and by what" on the teach-back mark and on publishing, were read for lines that disagree with it.

Read beside it: `AGENTS.md`, `INDEX.md`, the teach-back playbook, and decisions 0023 and 0024. Code read: `wslib/teachback.py`, `wslib/mark.py` (`main_ref`, `left_out`, `fingerprint`, `walk`), and `tests/test_teach_back.py`.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|

No findings.

## Checked with no finding

- contradiction: the fingerprint leaves out the record paths, and `walk` passes a commit that changes only those, so a pass on one plan still reads `passed` when the branch holds another. The sentence gives that reason, and the playbook and decision 0024 say the same. Verified, read.
- step: the bullet asks no step of a reader. Verified, read.
- trigger: the bullet's bold opening still sums it up, and the headings are unchanged. Verified, read.
- enforcement: the sentence says what the mark does not hold, and claims no check for it. Verified, read.
- placement: a limit of the mark belongs in this section. What to do about it, to explain each plan, is left to the playbook, which the table's row links. Verified, read.
- eval-case: the sentence asks no new behavior of an agent. Verified, read.
