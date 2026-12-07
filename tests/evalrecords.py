"""What the eval tests share: what a case's hashes cover, and stored records made current in a copy of this repository.

The real records are stale whenever a change waits for its recording, so a test of the stamp or the gate that starts
from current records makes them current in its own copy first (renew). Nothing here touches this checkout's records.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import run as harness  # noqa: E402

GATED = ("big-report", "fix-a-bug", "nightly-job")


def hashes(name, root=ROOT):
    """{"shared" or an arm: (files, hash)} of a case, as the harness works it out."""
    covered = harness.Covered(name, root)
    found = {"shared": (covered.shared, covered.shared_hash)}
    for arm, given in harness.arms_for(covered.case, pathlib.Path(root)).items():
        found[arm] = covered.arm(arm, given)
    return found


def files(name, root=ROOT):
    """Every file a run of the case depends on, but the grading files."""
    return list(dict.fromkeys(f for listed, _ in hashes(name, root).values() for f in listed))


def renew(root, only=GATED):
    """Make the stored records of the cases current in the copy at root, as if their runs had just been made there."""
    root = pathlib.Path(root)
    for name in only:
        covered, folder = harness.Covered(name, root), root / "evals/runs" / name
        for path in [folder / "record.json"] + sorted(folder.glob("one-time/*/record.json")):
            record = json.loads(path.read_text(encoding="utf-8"))
            made = {key: record.pop(key, None) for key in ("model", "agent")}
            for key in ("covers", "guidance_sha256", "grader_covers", "grader_sha256", "shared_covers", "shared_sha256"):
                record.pop(key, None)
            arms = record.pop("arms")
            record.update({"shared_covers": covered.shared, "shared_sha256": covered.shared_hash,
                           "grader_covers": covered.grading, "grader_sha256": covered.grader_hash, "arms": {}})
            for arm, given in arms.items():
                if record.get("kind") == "one-time":
                    listed, digest = harness.arm_cover(covered, arm, *harness.one_time_arm(covered.case, arm, root), False)
                else:
                    listed, digest = covered.arm(arm, harness.arms_for(covered.case, root)[arm])
                runs = [{**made, **run} for run in given["runs"]]
                record["arms"][arm] = {**given, "milestone": given.get("milestone", "M4"), "covers": listed,
                                       "sha256": digest, "runs": runs}
            path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
