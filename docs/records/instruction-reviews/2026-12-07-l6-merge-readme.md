---
kind: record
last-reviewed: 2026-12-07
covers: README.md
reviewed-at: 49ee42d
---

# Instruction review: README.md

This records the instruction review of the README as M4 slice L6 leaves it after merging main, for its author.

**In short:** 1 finding, not blocking: 1 contradiction.

## Scope

In scope: the diff against fe788c7 to this page, in `.dispatch/change.diff`. It adds the merge policy to the rules row on draft pull requests, `ws.py ready` and `ws.py merge`, and two Limits bullets: "The merge policy's hook reads the working copy's manifest" and "Some spellings of an agent's `ws.py merge` get past the merge policy's hook". The rest of the page was read for lines the change makes false.

Read beside it: `AGENTS.md`, `INDEX.md`, decision 0023 as the diff adds it, `docs/changing-the-machinery.md`, `docs/adopt-the-workspace.md`, `docs/parts.md`, the defect register's rows the diff adds, and the slice's earlier records of this page. Code read: `wslib/merge.py`, `wslib/policy.py`, `wslib/mark.py` (`teach_back`, `gate`, `_teach_back`), `wslib/review.py` (`not_a_person`), `wslib/wscalls.py`, `parts/review_gate.py`, the case names in `parts/review_gate.cases.json`, the `review_gate` entry of `workspace.json`, `kit/kit.json` and `kit/seed/README.md`. The reviewer had no shell and ran no command, test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "Use it for your own team", step 7 | Not blocking. The step calls `python3 ws.py merge NUMBER` "the way an agent merges". It is written for a team's copy, whose origin has no `merge_policy` entry, so the policy there is `person`. The hook and the command both refuse an agent's `ws.py merge` there, as the rules row this change edits says: "a repository with no entry is `person`", and "an agent's `ws.py merge` is refused". The contract also says a person merges in a team's workspace. The refusal names the person, so nothing is merged; the reader is told the wrong thing about who merges. Say that a person merges with it from a terminal, or an agent where the merge policy is `agent`, and link decision 0023. `kit/seed/README.md` says the same in its step 7. The defect register already holds an open row for both. Verified, read: step 7, the rules row, `AGENTS.md`, `kit/kit.json`, `policy.read`, `_merges` in `parts/review_gate.py`, `review_gate` in `wslib/merge.py`, the register's row. | queued for the defect register, which holds it with the seed README's step: the row on the adopter's step on the repository's GitHub settings |

## Checked with no finding

- step: the change asks no new step of an agent. Every command, path and link it names exists. The examples in the second bullet match the code: `_here` places only the launcher word, `wscalls.starter` does not take a computed script word for `ws.py`, and `_command` skips the word after `--root`. Verified, read. That each line passes the whole hook is inferred here; the defect register records it as run.
- trigger: the page's opening and headings are unchanged, and each new bullet's bold lead names what it limits. Verified, read.
- enforcement: the rules row names the `review_gate` hook and the two commands. The hook has cases that refuse `ws.py merge` with no entry and with a `person` entry, `gate` refuses a publish with no passed teach-back mark, and `ws.py merge` refuses itself through `not_a_person`. The bullets say which of these a line can get past. Verified, read.
- placement: the policy sits on the row that already says who publishes and merges, and the known misses under "Limits". Verified, read.
- eval-case: the change asks no new behavior of an agent that the hook or the commands do not hold. Verified, read.
