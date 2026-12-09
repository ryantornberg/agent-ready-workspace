#!/usr/bin/env python3
"""Run a workspace's parts. The manifest, workspace.json, says which parts this workspace uses.

    python3 ws.py list                       # the parts, their kind and how many cases each has
    python3 ws.py selftest                   # run every part's own cases and report each failure
    python3 ws.py check                      # run the checks on the working folder
    python3 ws.py check --staged             # run them on exactly what is staged (the commit hook)
    python3 ws.py check --changed-from REF   # treat files edited since REF as changed (CI)
    python3 ws.py hook before-shell          # decide one event in the workspace's shape, read as JSON on standard input
    python3 ws.py hook before-edit --tool claude-code   # the same, from one agent tool's own payload
    python3 ws.py baseline                   # record the checks' current errors as tolerated, in baselines/
    python3 ws.py check --message FILE       # check a commit message and the commit's identities (commit-msg hook)
    python3 ws.py ledger                     # this working copy's edit ledger: open or closed, and its paths
    python3 ws.py ledger --add PATH ...      # record files this session wrote another way, by name
    python3 ws.py ledger --close             # close it, for a person's own commit
    python3 ws.py ledger --committed         # drop the last commit's paths (the post-commit hook)
    python3 ws.py merge NUMBER               # merge a pull request with a merge commit, once CI passed on its head
    python3 ws.py handoff NOTE               # mark NOTE as this branch's handoff note, shown at the next session start
    python3 ws.py handoff --done             # clear this branch's handoff marker (--done BRANCH: another branch's)
    python3 ws.py handoff                    # list this working copy's handoff markers, pending or merged
    python3 ws.py dispatch TEMPLATE --tier TIER --input NAME=VALUE ...   # one fresh session from a template file
    python3 ws.py review round --request FILE   # the pre-pass, then a session per dimension the range calls for
    python3 ws.py review collect             # judge each session from its transcript; write the completion record
    python3 ws.py review status              # the tip's review status, and the branch's review sessions against its cap
    python3 ws.py review mark                # write the review mark for the reviewed commit, or say why not
    python3 ws.py review gate --base B --head H   # a pull request's review gate, as CI, ready and merge run it
    python3 ws.py defects check              # each deferred finding names an open row of the defect register
    python3 ws.py ready NUMBER               # publish a draft pull request once its head passes the review gate
    python3 ws.py teach-back                 # a person explains the change at HEAD; a fresh session grades it
    python3 ws.py with-secrets NAME -- PROGRAM ...   # run PROGRAM with NAME from the secrets file, in its environment only
    python3 ws.py kit                        # the kit manifest: each file with its class and hash, and the proof states
    python3 ws.py adopt PATH                 # make an instance of this kit in PATH, an empty folder
    python3 ws.py drift                      # in an instance: each synced file edited or deleted since its lock
    python3 ws.py upgrade PATH               # take this kit into the instance in PATH; refuses on drift

The engine is the folder wslib/; this file only starts it. wslib/runner.py says how the commands work.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from wslib.runner import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
