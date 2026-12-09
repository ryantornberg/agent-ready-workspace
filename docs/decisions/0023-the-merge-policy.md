---
kind: decision
status: accepted
date: 2026-12-05
deciders: the maintainer, through M4's approved plan, slice L6; the slice's builder for what the plan left open, named below
last-reviewed: 2026-12-05
---

# 0023: A merge policy per repository says whether agents or a person publish and merge, and a repository with no entry is a person's

**In short:** the `review_gate` part's manifest entry holds `merge_policy`, which names each repository `agent` or `person`. In an `agent` repository, agents publish and merge once CI passes. In a `person` repository, an agent opens drafts and never merges. `ws.py ready` refuses it a head with no passed teach-back mark. Until M4's slice Z changes the contract's rule, a person publishes there too. A repository with no entry is `person`, so an instance the kit makes starts that way.

## Context

The maintainer has let agents publish and merge in this repository since M1. The contract said that in a team's workspace a person does both, but nothing held that: an instance's agents could publish and merge as they do here.

M4's plan, `docs/plans/m4-fail-closed-guards-review-loop-and-evals.md`, settles a merge policy per repository, `agent` or `person`, in slice L6. Slice L3 built the two commands an agent publishes and merges with, `python3 ws.py ready NUMBER` and `python3 ws.py merge NUMBER`. Each runs the review gate with the engine as the pull request's base commit holds it. L3 also made `review_gate` refuse an agent's `gh pr ready` and `gh pr merge` in every repository. Slice L5 builds teach-back: a person explains a change in their own words, and a fresh session grades the explanation and records a mark.

The engine refuses any top-level manifest key but five, so the policy lives in a part's entry.

## Decision

- **Where it lives.** `merge_policy` in the `review_gate` entry of `workspace.json` maps a repository, named as the outward-write list names it, `HOST/OWNER/NAME`, to `agent` or `person`. Names match without regard to case or a trailing `.git`, as GitHub matches them. `wslib/policy.py` reads it for the hook, and `merge_policy` in `wslib/merge.py` reads it at a commit for both commands, by the same rule.
- **No entry means `person`.** So does a value that is neither word, a `merge_policy` that is not a map, and a repository with no origin. Amended 2026-12-07 by M4 slice L6's builder: so do two entries for one repository that disagree, and a base commit's manifest that cannot be read. The kit seeds an empty map, so an adopted instance starts as `person`.
- **`agent`.** Agents publish with `ws.py ready` and merge with `ws.py merge`, once CI passes on Linux, macOS and Windows. Teach-back runs at a plan's approval only.
- **`person`.** An agent opens drafts. `ws.py ready` publishes a pull request only when a passed teach-back mark stands at its head commit, whatever the range changes. The base's engine reads that mark, as it reads the review mark. An agent's `ws.py merge` is refused twice. The `review_gate` hook refuses it before the command runs. The command refuses itself when it is not at a person's terminal: when an agent tool's marker variable is set, or standard input is not a terminal, as `ws.py review cap` judges it. A person's `ws.py merge` from a terminal passes, since no hook runs there.
- **Which manifest counts.** `ws.py ready` and `ws.py merge` read the policy from the base commit's manifest, so a pull request cannot change its own policy. The hook reads the working copy's manifest, as every hook reads its entry. The command's own check backs it. Amended 2026-12-08 by M4 slice L5's builder, as the maintainer asked (Q156): the base commit alone was not enough for `ws.py ready`. An agent could base a pull request on a branch of its own that says `agent`, publish it with no teach-back, then move it to main. So when the base is not the repository's default branch, `ws.py ready` first reads the policy at the default branch's commit, both as GitHub names them. Where that policy is `person`, it refuses before the base's engine runs. `ws.py merge` still reads the policy of the branch it merges into, since a merge changes that branch alone.
- **The hook reads one repository.** It reads the policy for this repository's origin, through a fact of its own, `"origin"`, and only for a `ws.py` at the top of a working copy of this repository. Any other `ws.py` it finds on the line reads as `person`, since the hook cannot read the policy of the repository it merges in. A command word the hook cannot read, as from a variable, is judged as `merge`, and a shortened `--root` is read as `ws.py`'s parser reads it.
- **The contract's rule holds until slice Z.** The contract says a person publishes and merges in a team's workspace. M4's plan has slice Z name the merge policy in that rule, criterion 49. Until then, in a `person` repository, a person publishes, and `ws.py ready`'s teach-back check is a second gate, not a permission. An instance that names its repository `agent` changes its own contract's rule to match.
- **Before slice L5, no teach-back mark is read.** `teach_back` in `wslib/mark.py` answers `none` until L5 writes the mark and reads it there. So in a `person` repository, `ws.py ready` refuses every pull request until then, and a person publishes it. The builder chose this. The plan places the mark beside the review mark, and says it is bound to the grader's transcript, but names no format. Amended 2026-12-08 by M4 slice L5's builder: L5 has landed, and `teach_back` reads the mark of [decision 0024](0024-teach-back.md) through `read` in `wslib/teachback.py`. It takes the change from the pull request's base commit, as the review gate does, and not from the clone's own `main`. So a commit that only a local `main` holds is never taken for one main brought in. A mark that reads `skipped` does not publish.
- **`gh pr ready` leaves `outward_write`'s allow list.** `ws.py ready` is the one way an agent publishes. `review_gate` already refused `gh pr ready`; now `outward_write` does too, on a listed repository.
- **The policy never widens where agents may write.** `outward_write` still decides every write it judges. `ws.py ready` and `ws.py merge` call `gh` themselves, where no hook runs, so an `agent` entry counts only for a repository the outward-write list names. Otherwise it reads as `person`. The commands read the tracked list at the base commit. The hook reads both lists, the tracked one and the one kept outside the repository, as `outward_write` reads them. The builder chose this.
- **In this repository,** every repository the tracked list `outward-repos.json` names has an entry, and every entry names one of them. So no entry names a repository from the list kept outside the repository, whose names must stay private. Only this repository's own entry acts in M4. `tests/test_merge_policy.py` holds both.

## What it gave up

- **A `person` repository cannot publish through `ws.py ready` until slice L5.** A person publishes there, from GitHub or their own terminal. Amended 2026-12-08 by M4 slice L5's builder: `ws.py ready` can publish there now, with a passed teach-back mark at the head. A change whose teach-back was skipped, however small, is still published on GitHub.
- **In a `person` repository, `ws.py ready` publishes no stacked pull request,** which is one based on another branch. A person publishes it on GitHub, or it waits until it is based on the default branch. `ws.py ready` also makes one more `gh` call, and two when the base is another branch. Amended 2026-12-08 by M4 slice L5's builder.
- **The hook trusts the working copy's manifest.** An agent that edits its own `workspace.json` to name its repository `agent` gets past the hook. `ws.py merge` still reads the base's manifest and refuses an agent there. A line built to look like a person's terminal gets past that too, as the README's limits say of every person-only command.
- **Some spellings get past the hook.** Beside the runners the last rejected option names, a review found three: a launcher given another repository's script or folder, a `ws.py` path computed when the line runs, and a word after `--root` that the shell splits into several. The command's own check is then the only refusal. The README's limits show each. Amended 2026-12-07 by the maintainer, who accepted the three rather than add code: the shell guards are for accidents, and the hook's reading of the command word had been patched once already.
- **A pull request whose base is from before this slice is a person's to publish and merge.** That base's manifest names no policy, so this slice's `ws.py merge` reads it as `person`. Its engine does not know the publish check, so this slice's `ws.py ready` refuses and says so. The pull request that adds this policy is one. Amended 2026-12-07 by M4 slice L6's builder.
- **Under Codex only the terminal check applies.** Codex sets no marker variable, as the README's limits say for `person_only`.
- **`ws.py merge` makes three more git calls,** which read the base commit's manifest and outward-write list and the origin again. **`ws.py ready` makes two more,** in the base's engine, which has read the manifest already: the list and the origin. Amended 2026-12-08 by M4 slice L5's builder: that count is for a pull request into the default branch of an `agent` repository. For another base, `ws.py ready` also looks up the default branch's commit and reads its manifest, its list and the origin. In a `person` repository, it reads the teach-back mark and the records behind it too.

## Options rejected

- **A top-level manifest key.** The engine refuses any key but its five, and the plan settled that the policy lives in a part's entry.
- **A field in `outward-repos.json`.** That list says where agents may write. Who merges is a different question, and the plan says the policy never widens where agents may write.
- **An `agent` entry that counts whether or not the list names the repository.** Then naming a repository `agent` would let `ws.py merge` write where `outward_write` refuses an agent's push.
- **The head commit's manifest.** A pull request could then name its own repository `agent` and publish itself.
- **A teach-back mark format chosen in L6.** L5 designs the mark and binds it to the grader's transcript. A reader written now would accept a file with no grader behind it.
- **Refusing another base in every repository.** Agents publish stacked pull requests here, where the policy is `agent`, and nothing is skipped by that. Amended 2026-12-08 by M4 slice L5's builder.
- **Refusing an agent's `ws.py merge` by the hook alone.** The hook does not see `ws.py` behind a runner its parser does not read, such as `uv run`. The command's own check closes that, as it does for `ws.py review cap`.

## Revisiting

- When slice L5 lands, `teach_back` reads its mark, and a recorded run shows `ws.py ready` allowed with it. Amended 2026-12-08 by M4 slice L5's builder: both are done; the run is `tests/records/merge-policy-run.json`.
- When M6 runs the review loop on a pinned repository's pull requests, the policy may name those repositories too.
- When M10 gives agents an identity of their own, the policy may move to the git host's own rules.
