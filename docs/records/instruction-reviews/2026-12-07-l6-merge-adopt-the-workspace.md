---
kind: record
last-reviewed: 2026-12-07
covers: docs/adopt-the-workspace.md
reviewed-at: 49ee42d
---

# Instruction review: docs/adopt-the-workspace.md

This records the instruction review of adopt the workspace as M4 slice L6 leaves it after merging main, for its author.

**In short:** 3 findings, none blocking: 2 contradiction, 1 step.

## Scope

In scope: the diff against fe788c7 to this page, in `.dispatch/change.diff`. It rewrites one row of "What does not transfer", "Who publishes a pull request", to name the merge policy. The whole page was read for lines the row must agree with: step 6, the done table, the rules table, and the lifecycle map's row that came from main.

Read beside it: `AGENTS.md`, `INDEX.md`, `README.md`'s "Use it for your own team", `kit/seed/README.md`, decision 0023 as the diff adds it, `docs/changing-the-machinery.md`, and the earlier records of this page from slices L6 and L7. Code read: `kit/kit.json`, `wslib/policy.py`, `wslib/merge.py` (`merge_policy`, `review_gate`, `ready`), `wslib/mark.py` (`teach_back`, `gate`, `_teach_back`), `wslib/shellfacts.py` (`list_entries`), `parts/review_gate.py` (`_merges`). The reviewer had no shell and ran no command, test or check.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | contradiction | "What does not transfer": the row "Who publishes a pull request" | Not blocking. The row says "`ws.py ready` refuses an agent a head with no passed teach-back mark". The command refuses everyone, not only an agent: `_teach_back` asks for the mark whenever the policy is `person`, and `ready` never tests who runs it, unlike `ws.py merge`, which lets a person at a terminal go on. Until slice L5 no mark can pass, so in a new instance `ws.py ready` refuses every pull request, the person's own run included. Decision 0023 says so: "`ws.py ready` refuses every pull request until then", and a person publishes "from GitHub or their own terminal". As written, the row tells the person who publishes that the command works for them. Drop "an agent", and say the person publishes on GitHub until slice L5. Verified, read: `wslib/mark.py`, `wslib/merge.py`, decision 0023. | fixed, in the merge of main at `ea5fdb1`: the row says the command refuses every such head, whoever runs it, and that the person publishes on GitHub until slice L5 |
| 2 | step | The same row, its last sentence | Not blocking. "A person names the repository `agent` there and in `outward-repos.json`" reads as writing `agent` in both files. `outward-repos.json` holds only repository names, each `HOST/OWNER/NAME`, and no policy. An entry in any other form empties the whole list, so every write to a repository is refused until a person repairs it. Say that a person sets the repository to `agent` in `merge_policy`, and lists it in `outward-repos.json` as the README's step 6 says. Verified, read: `list_entries` in `wslib/shellfacts.py`, `README.md` step 6. That a reader would write the word in the list is inferred. | fixed, in the merge of main at `ea5fdb1`: the row says to set `agent` in `merge_policy` and to make sure `outward-repos.json` lists the repository |
| 3 | contradiction | "Rules": "In an instance, a person publishes pull requests."; "Steps", step 6 | Not blocking. The changed row gives an instance a supported way to let agents publish and merge. The rule still says a person publishes in an instance, and step 6 says "with a person publishing the pull request", neither with an exception. The row tells the person to change the contract's rule to match, but this page is synced, so its rule stays as the kit wrote it unless the instance keeps its own copy. An agent in an `agent` instance then reads two answers. It errs toward the person, so nothing is published that should not be. Add "unless its merge policy names it `agent`" to the rule and to step 6. Verified, read: this page, `kit/kit.json`, which classes `docs/` as synced and `AGENTS.md` as seeded. | fixed, in the merge of main at `ea5fdb1`: the rule and step 6 both make the exception |

## Checked with no finding

- trigger: the purpose sentence and the **In short** line are unchanged and still describe the page. Verified, read.
- enforcement: the row's other claims hold. The kit seeds an empty `merge_policy`, a repository with no entry reads as `person`, the hook refuses an agent's `ws.py merge` there, and an `agent` entry counts only for a repository the outward-write list names. Verified, read: `kit/kit.json`, `policy.read`, `_merges`.
- placement: who publishes in an instance belongs in the table of what does not transfer, and the row links decision 0023 for the reasons. Verified, read.
- eval-case: the page is marked `proof: unproven` with `prove-by: M5`. Verified, read: its front matter.
