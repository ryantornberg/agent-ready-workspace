"""CI's second judge of a change to evals/grade.py (Q117): the base commit's grade.py re-grades the runs the base
already holds, so a grading change cannot certify itself.

    wslib/launch.sh BASE_ENGINE/wslib/base_grade.py ROOT BASE

CI unpacks ws.py and wslib/ as the pull request's base commit holds them and starts this file from there, so the
pull request's own code chooses neither the judge nor which runs it judges. It reads grade.py as BASE holds it from
git, never the checkout's copy, and runs it once, over ROOT, with ROOT's cases, hooks and parser, as grade.py's own
base pass does (M4 slice H0a). It calls the copy's regrade_records(root) and reads its lines as
"<record>: <arm> <transcript>: ...", the call and the form grade.py's docstring promises to keep.

It judges only what BASE holds. A run recorded since BASE, a transcript that BASE lacks or that holds other content
read as JSON, the base's copy never graded: its lines, the counts of an arm that holds one, and every line on a
record BASE lacks are left to ROOT's own grade.py, which re-grades every run in the step before. A line in a form not
read here is kept. Every failure to read, load or run the base's copy is a difference: nothing passes unjudged.

Exit 0 when the base's copy finds no difference on the runs BASE holds, 1 when it finds one or cannot judge, 2 on a
bad call. It imports nothing from the engine, and drops its own folder from the import path when run as a script,
so no module beside it, such as secrets.py, stands in for one of the standard library's.
"""
import os
import sys

if __name__ == "__main__":
    _HERE = os.path.dirname(os.path.abspath(__file__))
    sys.path[:] = [p for p in sys.path if os.path.abspath(p or os.curdir) != _HERE]

import json  # noqa: E402
import pathlib  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
import types  # noqa: E402

LINE = re.compile(r"(?P<record>evals/runs/\S+/record\.json): (?P<rest>.*)", re.S)
RUN_LINE = re.compile(r"(?P<arm>\S+) (?P<run>\S+\.json): ")
ARM_LINE = re.compile(r"(?P<arm>\S+): ")


def _git(root, *args):
    """git's output as bytes, or None when it fails."""
    try:
        done = subprocess.run(["git", "-C", str(root), *args], capture_output=True, stdin=subprocess.DEVNULL)
    except OSError:
        return None
    return done.stdout if done.returncode == 0 else None


def _parsed(data):
    try:
        return json.loads(data) if data is not None else None
    except ValueError:
        return None


def held(root, base):
    """(records, new): the record.json paths BASE holds under evals/runs, and the transcripts under evals/runs that
    BASE does not hold as they are, by path and content read as JSON. A file only re-written in another layout is
    not new. Raises RuntimeError when git cannot say."""
    listed = _git(root, "ls-tree", "-r", "-z", "--name-only", base, "--", "evals/runs")
    changed = _git(root, "diff", "--name-only", "--no-renames", "-z", base, "--", "evals/runs")
    added = _git(root, "ls-files", "-z", "-o", "--exclude-standard", "--", "evals/runs")
    if listed is None or changed is None or added is None:
        raise RuntimeError(f"git cannot list evals/runs at the base commit {base[:12]} or since it")
    split = lambda data: {p for p in data.decode("utf-8", "surrogateescape").split("\0") if p}  # noqa: E731
    records = {p for p in split(listed) if p.endswith("/record.json")}
    new = set()
    for path in split(changed) | split(added):
        disk = pathlib.Path(root) / path
        if not path.endswith(".json") or path.endswith("/record.json") or not disk.is_file():
            continue
        then = _git(root, "show", f"{base}:{path}")
        if then is None or _parsed(then) != _parsed(disk.read_bytes()):
            new.add(path)
    return records, new


def arms_with_new(root, new):
    """(record, arm) pairs whose arm, in ROOT's record, lists a run in new."""
    found = set()
    for record_path in sorted(pathlib.Path(root).glob("evals/runs/**/record.json")):
        where = record_path.relative_to(root).as_posix()
        folder = where.rsplit("/", 1)[0]
        try:
            arms = json.loads(record_path.read_text(encoding="utf-8")).get("arms", {})
            for arm, given in arms.items():
                if any(f"{folder}/{run.get('transcript')}" in new for run in given.get("runs", [])):
                    found.add((where, arm))
        except (OSError, ValueError, AttributeError, TypeError):
            continue                 # a record that cannot be read is the base's copy's to name
    return found


def judged(line, records, new, arms):
    """Whether a line of the base copy's is on what BASE holds, and so stands as a difference."""
    found = LINE.match(line)
    if not found:
        return True
    record, rest = found["record"], found["rest"]
    if record not in records:
        return False
    folder = record.rsplit("/", 1)[0]
    run = RUN_LINE.match(rest)
    if run:
        return f"{folder}/{run['run']}" not in new
    arm = ARM_LINE.match(rest)
    if arm:
        return (record, arm["arm"]) not in arms
    return True


def base_copy(root, base):
    """grade.py as BASE holds it, loaded so that it grades root with root's cases, hooks and parser."""
    data = _git(root, "show", f"{base}:evals/grade.py")
    if data is None:
        raise RuntimeError(f"git cannot read evals/grade.py at the base commit {base[:12]}")
    module = types.ModuleType("grade_at_base")
    module.__file__ = str(pathlib.Path(root) / "evals" / "grade.py")   # its ROOT is root, as grade.py's own base pass
    exec(compile(data.decode("utf-8-sig").replace("\r\n", "\n"), f"{base[:12]}:evals/grade.py", "exec"),
         module.__dict__)
    return module


def judge(root, base):
    """(differences, summary): the base commit's grade.py over the runs BASE holds. Fails closed."""
    root = pathlib.Path(root).resolve()
    where = f"the base commit's grade.py ({base[:12]})"
    try:
        records, new = held(root, base)
        arms = arms_with_new(root, new)
        lines = base_copy(root, base).regrade_records(root)
        if not isinstance(lines, list) or not all(isinstance(line, str) for line in lines):
            raise TypeError(f"regrade_records returned {type(lines).__name__}, not a list of lines")
    except Exception as error:      # any failure of the base's copy fails closed
        return [f"by {where}: it cannot re-grade: {type(error).__name__}: {error}"], f"{where} could not judge"
    kept = [line for line in lines if judged(line, records, new, arms)]
    summary = f"{where} judged the runs the base holds"
    if len(kept) < len(lines):
        summary += (f"; {len(lines) - len(kept)} line(s) it gave on runs or records new since the base were left to "
                    f"this tree's grade.py, which the base's copy never graded")
    return [f"by {where}: {line}" for line in kept], summary


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2 or any(arg.startswith("-") for arg in argv):
        print(__doc__, file=sys.stderr)
        return 2
    root, base = argv
    commit = _git(root, "rev-parse", "--verify", "-q", f"{base}^{{commit}}")
    if not commit:
        print(f"base_grade: {base} names no commit in {root}", file=sys.stderr)
        return 2
    differences, summary = judge(root, commit.decode("ascii", "replace").strip())
    for line in differences:
        print(line)
    print(f"re-graded the stored transcripts the base holds: {'no' if not differences else len(differences)} "
          f"difference(s); {summary}")
    return 1 if differences else 0


if __name__ == "__main__":
    sys.exit(main())
