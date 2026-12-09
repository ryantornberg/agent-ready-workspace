---
kind: record
last-reviewed: 2026-12-08
covers: docs/playbooks/teach-back.md
reviewed-at: c7e236b, with the uncommitted change of the M4 slice L5 author
---

# Instruction review: docs/playbooks/teach-back.md

This records the instruction review of the teach-back playbook's new paragraph on stacked pull requests, for the slice's author.

**In short:** 1 finding, not blocking: 1 step.

## Scope

In scope: the uncommitted diff against c7e236b to this page, in `.dispatch/change.diff`. It adds one paragraph to "When it runs": a pull request based on another branch waits for its teach-back until it is based on main. The steps, "The mark" and the rules table were read for lines that disagree with it.

Read beside it: `AGENTS.md`, `INDEX.md`, procedure endings, git-host operations, changing the machinery, the README's limits, decisions 0023 and 0024, and the page's record `2026-12-08-l5-join-teach-back.md`, whose third finding this paragraph answers. Code read: `wslib/teachback.py`, `wslib/mark.py` (`main_ref`, `merge_base`, `fingerprint`, `walk`, `teach_back`, `gate`, `_teach_back`), `wslib/merge.py`, `wslib/lease.py` (`fast_forward`, `update_main`, `bring_up_to_date`), and `tests/test_merge_policy.py` from `Policy` on.

The session had no shell, so nothing was run. Evidence marked verified was read in the files named; what a command would do is marked inferred.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "When it runs", the new paragraph, and step 1 of "Steps" | Not blocking. The paragraph says to wait until the lower branch has merged and the pull request is based on main. Both happen on GitHub, and the command reads main from this clone: `main_ref` takes `origin/main` or the local `main`, and `run` fetches nothing. Step 1 does not ask for a fetch either. In a clone that has not fetched since the merge, the command still takes the change from the old main. The person then explains the lower branch's changes too and gets `Recorded as passed`, and `ws.py ready` later reads that mark as `none`, since the change from the real base is a different one. That is the wasted teach-back the paragraph is there to prevent. The workspace's own fetches do not always cover it: the one at session start skips a linked worktree, and the one after `ws.py merge` is skipped while the main copy has uncommitted changes or another live session holds it. Add to step 1, for a pull request: run `git fetch origin` before you ask the person. Not blocking, since it needs a stale clone and the gate refuses the mark rather than publish on it. Verified, read: `main_ref`, `run` and `status` in `wslib/teachback.py` and `wslib/mark.py`, and `bring_up_to_date` and `fast_forward`. Inferred: the whole sequence; not run. | fixed: step 1 asks for `git fetch origin` before the person is asked |

## Checked with no finding

- contradiction: an earlier mark does not fit after the lower branch merges, as the paragraph says. The mark's fingerprint is taken from the merge base with main, which moves up to the lower branch's commits, and `status` then answers that the change at the head is not the one explained. The refusal of any other base matches `other_base`; the code asks for the default branch, which is main here. A person may still publish a stacked pull request on GitHub with no teach-back, as "The mark", step 2 and decision 0023 say, and the paragraph does not forbid it. Verified, read.
- trigger: the paragraph narrows the second bullet of "When it runs" to a pull request based on main, right below it, and leaves a plan's teach-back alone. Verified, read.
- enforcement: the paragraph names `python3 ws.py ready` for the refusal, and `PersonOtherBaseTests` in `tests/test_merge_policy.py` holds it. The wait itself is guidance, and a mark earned too early is refused at publish. Verified, read. Inferred: the tests pass; not run.
- placement: when a teach-back runs belongs in this section, and why `ws.py ready` refuses another base stays in decision 0023, which "The mark" links. Nothing from procedure endings is restated. Verified, read.
- eval-case: the page is marked unproven with `prove-by: M6`. Verified, read.
