# Evals

A test of this workspace's guidance: does an agent that is given it do better than one that is not, and better than one given two lines instead? A small change to a playbook's wording can change what an agent does, and without a case nobody notices until it does the wrong thing in real work.

**In short:** this workspace has no outcome cases yet; the selection cases the kit gave with its wrappers test only which wrapper loads. Add an outcome case for the task your team repeats most, from a real failure, and, once a person has said yes to its 45 runs, record it with `python3 evals/run.py NAME --batch BATCH --count 45`, where NAME is the case's name and BATCH a name you give the batch. A page the kit marks proven was proven in the kit, on the kit's own cases; the `eval_record` check here gates only the pages this workspace proves itself.

## The cases

A case is a JSON file under `evals/cases/`, with the keys `name`, `playbook` (the page it tests), `scaffold_dir` (the folder the agent works in), `code_dir`, `acceptance` (a hidden acceptance test), `request` (the one-line request) and `graders`. Each grader has an `id` and a `type` from the list at the top of `grade.py`. The harness is `run.py`, `batch.py`, `grade.py`, `pool.py` and `proofkeys.py`, which the kit owns; `python3 evals/run.py --help` lists the run's options, such as the runs per arm. The model is the one the `eval_record` entry of `workspace.json` names under `model`, by its full id; set it to the small model you hand work to. The kit's own outcome cases test its invented order system and stay in the kit, so the first one here is your team's.

Each case runs three arms. [arms.json](arms.json) lists the files each arm is given: the guided arm gets the workspace's contract, index, playbook and definition of done; the two-line arm gets [two lines](two-line.md); the bare arm gets the scaffold only. Both files came from the kit and name its fix-a-bug playbook and that playbook's two habits. For a case on a playbook of your own, change both files to name yours, or have the case name its own arm files under `arms`.

## A batch

A run costs real agent time, so a person says yes to a number of runs, and a batch is every run started under that one yes. `--count` opens a batch with that number, 150 at most, and every later call names it with `--batch`. `run.py` starts no run past the count. Probes, failed runs and the sessions an agent starts inside its run all count. When a batch is full before a recording is done, ask for a new yes, and go on in a new batch with `--resume`. `run.py` cannot see the yes; it rests on the agent's word. The count is kept in `evals/runs/batch-BATCH.json`; commit it with the records. A usage file can also refuse a batch while your usage is high; the top of `batch.py` gives its path and its form, and with no file that check is off.

## The gate

Only pages marked proven are gated, as [decision 0006](../docs/decisions/0006-what-proven-means.md) says. For each case of a proven page, the record stores a hash over what its arms share: the case, its acceptance test, the scaffold and the harness that runs the agent, `run.py` and `proofkeys.py`. Each arm has its own hash, over the files it is given. The `eval_record` check compares them on every commit and in CI. An edit to a shared file fails the commit until the case is run again. An edit to what one arm alone is given, such as the contract, needs that arm only, while the milestone that recorded the other arms is still being built: `python3 evals/run.py NAME --arm guided --batch BATCH --count 15`, in a new batch with its own yes. Runs recorded before the manifest's `building` list named a milestone count as an older milestone's once it names one. Beside an older milestone's runs one arm alone is refused: record every arm again, with a yes to its 45 runs. The arms must have run on the same model, in the same milestone. One more hash covers the grading files: `grade.py`, and each hook a grader runs with the modules it imports. After a change to such a hook or module, `python3 evals/grade.py --recorded --stamp` re-grades every stored run and writes the new hash when no grade differs; a grade that differs means the case is run again. A change to `grade.py` itself, as a kit upgrade may bring, is not stamped onto older runs: run each case again. A proven page needs, pooled across its cases, 40 or more runs per arm, with the guided arm beating the two-line arm by a one-sided Fisher exact test at p < 0.05.

A synced page the kit marks proven is the exception. Its records stay in the kit, so the check reads its state from `kit.lock.json` and does not gate it here. Treat it as proven in the kit, not yet in this workspace: once your contract and index replace the samples, the kit's runs no longer test what your agents read.

So the kit left one rule out of this workspace's contract: that a change the eval covers, such as one to the contract or the index, reaches main only with its eval run on record, and a change to grading files alone, other than `evals/grade.py`, only with a re-grade that changes no grade. With no case of your own, no run could be made. When this workspace proves a page of its own, add that rule back to the contract's rules table. Tag it `eval_record#an edited playbook fails until its case is run again` for its first half, so a change to what its cases cover fails until they run again. Tag it `eval_record#an edit to a module the graded hook imports, two imports away, fails until the stamp` for its second.

## The wrappers' selection cases

Each [wrapper](../docs/playbooks/README.md#three-ways-to-follow-a-playbook) has two or more selection cases: a request that should fire it, and a nearby request, one a wrapper next to it owns, that should leave it quiet. They test only whether the right wrapper loads. They sit with the plugin, one folder per case in `plugin/evals/`, in the format `claude plugin eval` reads. The kit gave you its cases with its wrappers, and their requests still name its invented order system; rewrite each request in your team's words. To add a pair, copy an existing one and change the request and the wrapper's name. The `wrappers` check fails a wrapper that lacks either kind, and a Skill grader in any other form; it does not read a grader of another type.

A playbook or how-to you add with no `lane` key is a core procedure, and the `wrappers` check fails it until it has a wrapper under `plugin/skills/`, named after its file without `.md`, with one case of each kind. The check's waiting list is for the kit's own pages, as `docs/extend-the-workspace.md` says, so give a page of yours its wrapper. The check itself does not tell the two apart.

A run costs real agent time, so it runs in batches, and each batch needs a person's yes with a run count: its cases times their runs. A rerun after a rewrite is a new batch with its own yes. An agent with that yes runs the batch itself, and adds `--trust-plugin`: in a folder not yet trusted, `claude plugin eval` otherwise asks for a confirmation, and with no terminal to answer it the command exits 1. The agent stops before it would pass the count, and narrows a batch with `--case` or `--runs` to stay under it. No check holds the yes or the count; they rest on the agent's word. A person at a terminal may leave `--trust-plugin` out and answer the question there. Run them from the top of the workspace, on the small model you hand work to, without the run that leaves the plugin out:

```
claude plugin eval plugin --model haiku --ablation none --no-publish --trust-plugin --output-dir evals/selection/YYYY-MM-DD
```

Commit `evals/selection/YYYY-MM-DD/aggregate-result.json` and nothing else from the run, after searching it for your user name, home folder and git identity and replacing each with a placeholder. A wrapper that fails its case that fires in most of its runs is rewritten once, and the result is recorded either way, under the batch's date in `evals/selection/`. The wrappers are files the kit syncs, so a rewritten one fails the `kit_drift` check until you keep your copy with `python3 ws.py drift --keep PATH`; upgrades then leave that wrapper alone.

## Rules that make this worth doing

These are advice; no check holds them.

- When an agent goes wrong in real work, turn the failure into a case before you fix the guidance.
- Run the cases on the smaller models you hand work to, not only the largest.
- Write a new playbook only after a run without it shows the model failing at the task.
- Never describe the graders in a page the agent reads.
