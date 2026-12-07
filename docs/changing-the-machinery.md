---
kind: how-to
proof: unproven
prove-by: M4
last-reviewed: 2026-11-30
---

# Changing the machinery

Docs go straight to main, a guidance page after its instruction review. The scripts, hooks and CI that check them take a stricter path. It is for anyone, person or agent, about to change one of them.

**In short:** a doc change goes straight to the main branch. A machinery change goes to its own branch, is reviewed and marked, and merges only after CI passes on Linux, macOS and Windows. Machinery work runs at the driver tier.

## What counts as machinery

| Path | What it is |
|---|---|
| `ws.py`, `wslib/` | The engine: `wslib/` holds its code, and `ws.py` starts it. See [decision 0003](decisions/0003-the-engine-in-one-folder.md). |
| `parts/` | Every check and hook, and their cases |
| `tools/` | Lookups such as `symbols.py` |
| `evals/*.py`, `evals/cases/`, `evals/acceptance/`, `evals/arms.json`, `evals/one-time.json` | The eval harness, the graders, the batch count, the cases with their hidden acceptance tests, and what each arm is given. A change to most of these needs the eval run again; see [evals](../evals/README.md#the-gate). |
| `workspace.json` | The manifest: which parts run, and the tier binding |
| `.githooks/`, `.github/`, `.claude/settings.json`, `.codex/hooks.json` | The commit hook, CI and the agent tools' wiring |
| `.mcp.json`, `.codex/config.toml` | The browser server each agent tool runs; see [browsers](browsers.md) |
| `opencode.json` | The instructions opencode loads: the contract and the rule pages |
| `outward-repos.json` | The repositories agents may write to; see [decision 0004](decisions/0004-the-hook-contract.md). The guards refuse an agent's edit in the cases decision 0004 names, and the README's limits name what gets past them; a person edits it on a branch and opens the pull request. It holds data, not code, so step 2's failing case does not apply to it. |
| `tests/` | The tests of all of the above |
| `baselines/` | The findings each check tolerates; see [baselines](parts.md#baselines) |
| `kit/`, `kit.lock.json` | What the kit gives an instance, and an instance's record of it; see [decision 0007](decisions/0007-the-kit.md). The lock holds data that `ws.py upgrade` and `ws.py drift --keep` write, so step 2's failing case does not apply to it; an upgrade changes the engine and the lock together. A change to a seed page, `kit/seed/README.md` or `kit/seed/evals-README.md`, is also a guidance change and takes the instruction review too. |

Everything else is a doc. The table is the `machinery` list of the `direct_push` part in [workspace.json](../workspace.json), and a test fails when the two differ.

## The path for a machinery change

1. **Branch.** Name it after the work, such as `m1/slice-2`.
2. **Write the failing case first.** A part's case, or a test in `tests/`, that fails without the change.
3. **Run the three commands** and keep their output for the report:

   ```
   python3 ws.py selftest
   python3 ws.py check
   python3 -m unittest discover -b tests
   ```

   An instance made from the kit has no `tests/`, since the kit's tests stay in the kit. There, run `python3 ws.py drift` as the third command instead.

4. **Commit on the branch**, staging files by name.
5. **Push the branch, review and mark it, and open a draft pull request.** CI runs on three systems on the pull request; a run at each push of any branch comes with the workflow change a person merges after M4 slice L3. Review the branch with the [review orchestrator](playbooks/review-orchestrator.md), then mark the reviewed commit with `python3 ws.py review mark` and push the mark, as [the mark](playbooks/review-orchestrator.md#the-mark) says. Open the pull request as a draft: `review_gate` refuses one that is not, and one whose pushed tip has no mark when the range changes a machinery path or code under `src/`. In this repository an agent may push; in a team's workspace, a person does. When a reviewer leaves comments on it and the author is present to go through them, follow the [feedback walk-through](playbooks/feedback-walkthrough.md). With no author present, list the comments in your report and do not merge in step 6 until the author has answered them.
6. **Publish and merge once CI is green**, with `python3 ws.py ready NUMBER` and then `python3 ws.py merge NUMBER`. Each runs the review gate with the engine as the pull request's base commit holds it, and refuses a head that does not read `reviewed` when the range changes a machinery path or code under `src/`. `review_gate` refuses an agent's `gh pr ready` and `gh pr merge`. A pull request that changes `.github/workflows/` is published and merged by a person after its own review, since CI runs the pull request's own workflow; both commands refuse it. On a base from before slice L3, whose engine has no review gate, both refuse and say a person publishes and merges; so does this slice's own pull request. A red run on any one system blocks the merge. In this repository an agent may publish and merge; in a team's workspace, a person does. The merge also retargets the pull requests stacked on the branch, which the request to merge covers: see [which writes need a yes](playbooks/git-host-operations.md#which-writes-need-a-yes).

`python3 ws.py merge NUMBER` merges on GitHub and uses no working copy, so it works from a worktree while another session holds the main copy. It takes the pull request's number and nothing else: the repository is always this one's `origin`. It refuses a draft, a closed pull request and a branch from another repository. It reads the pull request's base and head commits and runs the review gate, as step 6 says, from the base commit's engine; the head must be in this clone, so fetch first. It reads the checks the base branch's rule requires, and refuses unless each one's newest run passed on the pull request's exact head commit. Only the pull request's own CI run counts: a run that a push or the weekly schedule started on the same commit does not. Then it runs `gh pr merge NUMBER --merge --match-head-commit SHA`, so a push after the check stops the merge. It checks that the result is a merge commit. Before it deletes the branch on GitHub, it retargets each open pull request based on that branch to the merged one's base, since GitHub closes a pull request whose base branch is deleted. When a retarget fails, or the stacked pull requests cannot be listed, it deletes nothing, names the pull requests it moved and the one it could not, and exits 2. Then report that to the person. Retargeting the rest by hand is not the helper's exception: ask the person first, as [git-host operations](playbooks/git-host-operations.md#which-writes-need-a-yes) says, then delete the branch once nothing is based on it. A retargeted pull request's earlier review covered the old range, so do not publish it until the person says whether that review stands, as [git-host operations](playbooks/git-host-operations.md#the-operations) says. Last, it brings the main working copy up to date when that is safe. When it is not safe, it says why: see [decision 0005](decisions/0005-concurrent-sessions-and-the-edit-ledger.md). It exits 0 when it merged, 1 when it refused, and 2 when a step failed. A step can fail after the merge, such as the branch's deletion; its message then says that the merge went through.

A merge is always a merge commit. A squash or a rebase rewrites the branch's commits, so once the branch is deleted, main no longer holds them. A proof anchor pinned to one of them then names a commit main does not have: see [decision 0006](decisions/0006-what-proven-means.md). The repository's settings on GitHub allow merge commits only, which also covers a merge from the web page.

A branch rule on GitHub requires all five CI jobs to pass before a pull request merges to main. It does not bind the repository's owner: an owner's direct push, and `gh pr merge --admin`, both go past it, and an agent using the owner's sign-in has the same power. Two parts close those routes for an agent's shell, and the second also refuses a squash or a rebase merge. The repository's settings, which allow merge commits only, keep every merge a merge commit, whatever made it:

- **`direct_push`, at the push.** The pre-push hook refuses a push to main that adds a commit changing a machinery path, and names each such commit with its path. A merge is judged by the commits it brings in, and by any change the merge commit makes itself. A machinery file renamed or moved away counts as a change to its old path. A doc-only push, and a push to any other branch, goes ahead. The hook reads the part, its cases, the engine library the part imports and the machinery list from the remote's current tip, so a push that edits the list is judged by the list it would replace. It runs only the push checks' cases. On a push to main it also loads each other check from the tip, without its cases, to read when it runs, so a check that cannot load at the tip still refuses the push; it loads no hook. On a push to any other branch it loads nothing. So a branch whose guard change turns one of the guard's cases into a refusal is pushed without `--no-verify`. The engine code that lists the pushed commits and runs the part is the working copy's own, so a commit that changes that code is judged by the code it brings. It refuses when it cannot list the commits being pushed, so fetch first; and it refuses a push to main when the remote's tip holds no readable manifest.
- **`no_admin_merge`, before a shell command.** It refuses `gh pr merge` with `--admin`, `--squash` or `--rebase`, in their short forms too, in any form the shared command-line parser follows. It refuses a `gh api` call to a pull request's merge endpoint whose `merge_method` is not `merge`, or whose body it cannot read. It refuses any API write whose path is a variable, and a GraphQL merge or auto-merge with another method, or whose query it cannot read. It cannot see a merge made through another program such as `curl`, an interpreter, a `gh` alias or a script.

**A command `no_admin_merge` cannot judge is refused too**, wherever it runs, since it might merge past CI: a program word or a gh subcommand that is a variable, such as `"$EDITOR" README.md`; text piped into a shell, such as `cat x | bash`; arguments that `xargs` or `find -exec` give `gh pr merge` or `gh api`; and a `gh pr merge` argument that is a variable. Write the command with literal words, such as the program's own name; to merge, run `python3 ws.py merge NUMBER`.

A first push that creates main checks the whole history being pushed. To create main in a new repository, push once with `--no-verify`.

## Rules

| Rule | Enforced by |
|---|---|
| A commit that changes a machinery path reaches main only through a pull request. | `direct_push#a commit that changes a part fails, naming the commit and the path` |
| No merge with `gh pr merge --admin`, which goes past red CI. | `no_admin_merge#a merge with the flag after the number` |
| A pull request merges with a merge commit, never a squash or a rebase. | `no_admin_merge#a squash merge`, `no_admin_merge#a rebase merge`, `no_admin_merge#an api merge whose method is squash` |
| An agent merges with `python3 ws.py merge NUMBER`, which merges only once every check the branch rule requires passed on the pull request's head commit, in the pull request's own run, and the head passed the review gate, and retargets the pull requests based on the branch before it deletes it. Its tests run it on recorded `gh` answers. `outward_write` refuses every other merge an agent makes through `gh`, a plain `gh pr merge --merge` included, since M4 slice G4, and `review_gate` refuses any `gh pr merge` since slice L3. | `prose`, `outward_write#gh pr merge --merge on the listed repository is refused: an agent merges with ws.py merge (M4 slice G4)`, `review_gate#gh pr merge 5 is refused in favor of ws.py merge` |
| An agent publishes with `python3 ws.py ready NUMBER`, which refuses a head the review gate refuses and a range that changes `.github/workflows/`. | `review_gate#gh pr ready is refused in favor of ws.py ready`, `prose` |
| A part leaves the manifest only by being listed under `retired`, with a reason. The runner refuses any other removal; it is not a part, so the tag is `prose`. | `prose` |
| A change the eval covers fails the commit check until the eval has run again and its new records are committed. A change to what one arm alone is given needs that arm's runs only, while the milestone that recorded the others is being built. | `eval_record#an edited playbook fails until its case is run again`, `eval_record#in a later milestone than the other arms', an edited playbook asks for every arm`, `eval_record#and an edit to the harness` |
| An eval run starts only inside a [batch](../evals/README.md#a-batch), which needs the maintainer's yes with a run count, and none starts past that count. `run.py` refuses both a run with no batch and one past the count; it is not a part, so the tag is `prose`. The yes rests on the agent's word, and helpers an agent starts inside its run can still pass the count. | `prose` |
| A change to a hook a grader runs, or a module it imports, fails the commit check until `python3 evals/grade.py --recorded --stamp` re-grades every stored transcript with no difference and writes the new grader hash. A change to `evals/grade.py` itself is not stamped onto runs graded before it; CI's check against the pull request's base holds that, not the commit check, which judges against the last commit. A record with no grader hash fails. | `eval_record#after the stamp, an edit to a module the graded hook imports passes, with runs the base holds unchanged`, `eval_record#an edit to grade.py is not stamped onto runs the base holds unchanged`, `eval_record#a record with no grader hash fails` |
| Open no pull request for such a change until the commit with its new records passes every hook. | `prose` |
| A pull request with review comments nobody has gone through with the author is not merged; the comments go in the report. | `prose` |
| Before each push of a branch committed with `--no-verify`, every commit message passes the message checks, which `python3 ws.py check --commits origin/main..HEAD` runs on each commit, and every commit's diff passes the deny-list scan. | `prose` |

## Traps

- **The hooks guard the session that edits them.** A part with a failing case is refused. A hook call loads only the hooks for its event, so a broken check no longer refuses anything, and a broken hook refuses only its own event: with a broken shell hook, the edit tools still work. Four things still refuse every hook call, because the runner cannot tell whether a hook would refuse: a manifest it cannot read, a manifest whose `version` differs from the engine's, a part file that is missing, and a part whose `KIND` line it cannot read. A manifest entry with no `why`, or an unknown key, fails every other command but does not refuse a hook call. [Parts](parts.md#a-hook) says how a part declares its kind.
  - Change a part's code and its cases in one step, and run `python3 ws.py selftest` before the next tool call.
  - If the session is locked out, the person repairs the file from their own terminal, where the agent's hooks do not run.
  - Change the engine's `VERSION` and the manifest's `version` in one step: on a branch in its own working copy, then a merge or a checkout. Edited one at a time in the working copy the session runs in, they lock the session out.
- **A part leaves the manifest only by being retired.** A manifest that drops a part the last commit used fails `check`, and in CI the base branch's manifest decides. List the part under `retired` with a reason. See [removing a part](parts.md#removing-a-part).
- **A change the eval covers cannot pass the commit check until the eval has run, or, for a graded hook or its imports alone, the stamp.** `eval_record` refuses it by design, and says which arm, or that every arm, must be recorded again. A recording is a [batch](../evals/README.md#a-batch) of agent runs: ask the maintainer for a yes to its run count before you open one with `--batch NAME --count N`. `run.py` writes every hash, so a new recording needs no stamp. A change to a hook a grader runs, or to a module it imports, needs no run: run the stamp, `python3 evals/grade.py --recorded --stamp`, and commit the records it rewrites with the change, with no `--no-verify`. When the stamp finds a grade that differs, it writes nothing; record the case again. A change to `evals/grade.py` itself is not stamped: record every gated case again, every arm. [The gate](../evals/README.md#the-gate) has the detail. To save a change that needs the runs before the costly runs, commit it on its branch with `git commit --no-verify`, after `python3 ws.py check --staged` shows only the `eval_record` findings, and run `python3 ws.py check --message FILE` on the message by hand, since `--no-verify` skips that hook too. Before every push of that branch, run the checks `--no-verify` skipped on every commit it holds: `python3 ws.py check --commits origin/main..HEAD`, which runs the message checks on each commit's message, and the `deny_list` check on each commit's diff, since a pushed branch on a public repository is visible at once. Push the branch, but open no pull request until the commit with the records passes every hook.
- **A check you cannot run in CI.** The `deny_list` check reads a private list from the file `WS_DENY_LIST` names, or from `~/.config/agent-ready-workspace/deny-list.txt`. CI has no list, so it warns and checks nothing. Commit on a machine that has the list.
