"""CI's second judge of a change to evals/grade.py (Q117): the base commit's grade.py re-grades the runs the base
already holds, so a grading change cannot certify itself.

    wslib/launch.sh BASE_ENGINE/wslib/base_grade.py ROOT BASE

CI unpacks ws.py and wslib/ as the pull request's base commit holds them and starts this file from there, so the
pull request's own code chooses neither the judge nor which runs it judges. It reads grade.py as BASE holds it from
git, never the checkout's copy, and runs it once, over ROOT, with ROOT's cases, hooks and parser, as grade.py's own
base pass does (M4 slice H0a). It calls the copy's regrade_records(root) and reads its lines as
"<record>: <arm> <transcript>: ...", the call and the form grade.py's docstring promises to keep.

It judges only what BASE holds, by content. A transcript whose content, read as JSON, no transcript of BASE holds,
the base's copy never graded: its lines, the counts of an arm that lists one, and the lines on a record BASE lacks
whose every run is such a transcript, are left to ROOT's own grade.py, which re-grades every run in another step. A
run BASE holds stays the base's to judge under any name or folder. An arm or transcript name that is not one word
is refused, since a line about it could read as a line about another run. A line in a form not read here is kept.
Every failure to read, load or run the base's copy is a difference, an exit it raises included: nothing passes
unjudged.

Exit 0 when the base's copy finds no difference on the runs BASE holds, 1 when it finds one or cannot judge, 2 on a
bad call. It imports nothing from the engine, and drops its own folder from the import path when run as a script,
so no module beside it, such as secrets.py, stands in for one of the standard library's. ROOT goes on the import path
last, before the copy loads a hook, so the hook and the parser it imports find ROOT's wslib/ there but no module at
ROOT can stand in for one of the standard library's: grade.py's load_hook adds ROOT only when it is not already on
the path. A hook still runs ROOT's own code inside this process, as grading must.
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
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")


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


def _canonical(data):
    """A transcript's content read as JSON, in one layout, or None when it is not JSON."""
    parsed = _parsed(data)
    return None if parsed is None else json.dumps(parsed, sort_keys=True, separators=(",", ":"))


def base_transcripts(root, base):
    """The content, read as JSON, of every transcript BASE holds under evals/runs. Raises RuntimeError when git
    cannot say."""
    listed = _git(root, "ls-tree", "-r", "-z", base, "--", "evals/runs")
    if listed is None:
        raise RuntimeError(f"git cannot list evals/runs at the base commit {base[:12]}")
    blobs = []
    for entry in listed.decode("utf-8", "surrogateescape").split("\0"):
        info, _, path = entry.partition("\t")
        if path.endswith(".json") and not path.endswith("/record.json") and info.split(" ")[1:2] == ["blob"]:
            blobs.append(info.split(" ")[2])
    if not blobs:
        return set()
    try:
        done = subprocess.run(["git", "-C", str(root), "cat-file", "--batch"], input="\n".join(blobs).encode() + b"\n",
                              capture_output=True)
    except OSError as error:
        raise RuntimeError(f"git cannot read the base commit's transcripts: {error}")
    if done.returncode != 0:
        raise RuntimeError("git cannot read the base commit's transcripts")
    contents, data, at = set(), done.stdout, 0
    for _ in blobs:
        newline = data.index(b"\n", at)
        header = data[at:newline].split(b" ")
        if len(header) != 3 or header[1] != b"blob":
            raise RuntimeError(f"git cat-file answered {data[at:newline][:80]!r}")
        size = int(header[2])
        contents.add(_canonical(data[newline + 1:newline + 1 + size]))
        at = newline + 1 + size + 1
    contents.discard(None)
    return contents


def held(root, base):
    """(records, new): the record.json paths BASE holds under evals/runs, and the transcripts under evals/runs whose
    content, read as JSON, no transcript of BASE holds, whatever its name. A file only re-written in another layout,
    renamed or moved is not new. Raises RuntimeError when git cannot say."""
    listed = _git(root, "ls-tree", "-r", "-z", "--name-only", base, "--", "evals/runs")
    changed = _git(root, "diff", "--name-only", "--no-renames", "-z", base, "--", "evals/runs")
    added = _git(root, "ls-files", "-z", "-o", "--exclude-standard", "--", "evals/runs")
    if listed is None or changed is None or added is None:
        raise RuntimeError(f"git cannot list evals/runs at the base commit {base[:12]} or since it")
    split = lambda data: {p for p in data.decode("utf-8", "surrogateescape").split("\0") if p}  # noqa: E731
    records = {p for p in split(listed) if p.endswith("/record.json")}
    candidates = [path for path in sorted(split(changed) | split(added))
                  if path.endswith(".json") and not path.endswith("/record.json")
                  and (pathlib.Path(root) / path).is_file()]
    contents = base_transcripts(root, base) if candidates else set()
    new = set()
    for path in candidates:
        content = _canonical((pathlib.Path(root) / path).read_bytes())
        if content is not None and content not in contents:    # one that is not JSON stays the base's: it fails there
            new.add(path)
    return records, new


def read_records(root, new):
    """(arms, holding, refused) from ROOT's records: the (record, arm) pairs whose arm lists a run in new; the
    records that list a run not in new, which BASE holds; and a line for each arm or transcript name that is not one
    word."""
    arms, holding, refused = set(), set(), []
    for record_path in sorted(pathlib.Path(root).glob("evals/runs/**/record.json")):
        where = record_path.relative_to(root).as_posix()
        folder = where.rsplit("/", 1)[0]
        try:
            given_arms = json.loads(record_path.read_text(encoding="utf-8")).get("arms", {})
            for arm, given in given_arms.items():
                runs = [run.get("transcript") for run in given.get("runs", [])]
                for name in [arm] + runs:
                    if not isinstance(name, str) or not NAME.fullmatch(name):
                        refused.append(f"{where}: {name!r} is not one word, so a line on it could read as a line on "
                                       f"another run; name arms and transcripts with letters, digits, '.', '_' and '-'")
                if any(f"{folder}/{run}" in new for run in runs):
                    arms.add((where, arm))
                if any(f"{folder}/{run}" not in new for run in runs):
                    holding.add(where)
        except (OSError, ValueError, AttributeError, TypeError):
            holding.add(where)       # a record that cannot be read is the base's copy's to name
    return arms, holding, refused


def judged(line, records, new, arms):
    """Whether a line of the base copy's is on what BASE holds, and so stands as a difference. records: the records
    BASE holds, and those that list a run BASE holds."""
    found = LINE.match(line)
    if not found:
        return True
    record, rest = found["record"], found["rest"]
    folder = record.rsplit("/", 1)[0]
    run = RUN_LINE.match(rest)
    if run:
        return f"{folder}/{run['run']}" not in new
    arm = ARM_LINE.match(rest)
    if arm:
        return (record, arm["arm"]) not in arms
    return record in records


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
        arms, holding, refused = read_records(root, new)
        copy = base_copy(root, base)
        if str(root) not in sys.path:
            sys.path.append(str(root))      # last: a hook finds ROOT's wslib/, and no module at ROOT shadows the library
        lines = copy.regrade_records(root)
        if not isinstance(lines, list) or not all(isinstance(line, str) for line in lines):
            raise TypeError(f"regrade_records returned {type(lines).__name__}, not a list of lines")
    except BaseException as error:  # any failure of the base's copy, or an exit a hook raises, fails closed
        return [f"by {where}: it cannot re-grade: {type(error).__name__}: {error}"], f"{where} could not judge"
    kept = [line for line in lines if judged(line, records | holding, new, arms)]
    summary = f"{where} judged the runs the base holds"
    if len(kept) < len(lines):
        summary += (f"; {len(lines) - len(kept)} line(s) it gave on runs or records new since the base were left to "
                    f"this tree's grade.py, which the base's copy never graded")
    return [f"base_grade: {line}" for line in refused] + [f"by {where}: {line}" for line in kept], summary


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
