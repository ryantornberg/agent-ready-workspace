"""A review round: the pre-pass, the dimensions a range calls for, and their dispatch. `python3 ws.py review`.

`review round` scales a review to its diff, and prints why:

    The range changes                                   A full round starts
    guidance pages, plans or records only               nothing: the instruction review's trailers hold guidance
    tests or eval cases only                            code and test adequacy
    a pin bump under src/ only                          code, over the pinned repository's range between the pins
    any other machinery path, or code under src/,       code, architecture, security and test adequacy; reuse when the
    or a range that mixes rows                          range adds a file or a function; docs drift and the other
                                                        triggered dimensions when their triggers hold

A delta round, after an earlier reviewed commit, starts code over the delta; security when the delta changes a gate;
each dimension with a finding from an earlier round; the re-check of the rows marked fixed; and the whole-branch
pass. Reuse and docs drift run at the worker tier; the re-check at the worker tier, or the driver tier when the
range changes a gate: a check, a hook, a grader, CI or the commit hook.

Before any session starts, the pre-pass runs the build, lint and format commands at the merge base and at the tip,
each in a worktree of its own. On the author's own branch a new error or warning stops the round. Then the round
checks the branch's cap of review sessions, and dispatches each dimension through wslib/dispatch.py, all at once.
A reply with no closed report gets its one retry; a session stopped at its time limit is counted not complete.

`review collect` judges each session of the tip from its own transcript, and writes the tip's completion record and
findings record (wslib/collect.py). `review status` prints the branch's sessions against its cap. `review cap N`
raises the cap for one branch; a person runs it from a terminal. `review mark`, `review accept`, `review gate` and the
tip's answer in `review status` are the review mark's (wslib/mark.py, M4 slice L3).
"""
import concurrent.futures
import fnmatch
import os
import pathlib
import re
import shlex
import subprocess
import sys

from . import dispatch as dispatches
from . import parts as partlib

TEST_ADEQUACY_GUIDE = ('the sections "A bug fix: the red-green proof" and "Writing a good test" of '
                       'docs/playbooks/test-first.md, read as what to check, not steps to run')
GUIDES = {
    "code": "none",
    "architecture": "step 4 of docs/playbooks/architecture-review.md",
    "security": "none",
    "test adequacy": TEST_ADEQUACY_GUIDE,
    "accessibility and visual": "none",
    "contract": "none",
    "performance": "none",
    "data repair": "none",
    "reuse": "steps 2 to 4 of the reviewer's steps in docs/playbooks/reuse-checklist.md",
    "docs drift": ("steps 1 and 5 of docs/playbooks/impact-analysis.md, step 1 on the change named here and step 5 "
                   "for the pages likely stale; skip its step 7 offer and its step 8 return, and put any offer in "
                   "your reply"),
}
ADVISORY = ("reuse", "docs drift")
FOUR = ("code", "architecture", "security", "test adequacy")

# Paths whose change is a change to a gate: a check, a hook, a grader, CI or the commit hook, and the engine that
# runs them. The review_gate part's entry may set its own "gates" once slice L3 adds it.
GATES = ("ws.py", "wslib/", "parts/", ".githooks/", ".github/", "evals/grade.py", "evals/acceptance/",
         "evals/proofkeys.py", "workspace.json", ".claude/settings.json", ".codex/hooks.json")
TESTS = ("tests/", "evals/cases/", "parts/*.cases.json")   # evals/acceptance/ holds graders: a gate, not a test
OWN_RECORDS = ("docs/records/reviews/",)

# The triggered dimensions, for this sample's code. The review_gate part's entry may set its own "triggers".
TRIGGERS = {
    "accessibility and visual": {"paths": ["src/orders-web/"]},
    "contract": {"paths": ["src/orders-api/"]},
    "performance": {"paths": ["src/"], "added": r"(?i)\b(select|join|where|order by|foreach|while)\b|schedul|cron|Worker\b"},
    "data repair": {"paths": ["src/"], "names": r"(?i)migrat|repair|schema", "added": r"(?i)\b(alter|create|drop) table\b"},
}
FUNCTION = re.compile(r"^\+\s*(?:async\s+)?def\s+\w+|^\+.*\bfunction\s+\w+\s*\(|"
                      r"^\+\s*(?:export\s+)?(?:const|let)\s+\w+\s*=\s*(?:async\s*)?\([^)]*\)\s*=>|"
                      r"^\+\s*(?:public|private|protected|internal|static)\s[\w<>\[\],.?\s]*?\b\w+\s*\([^;]*$", re.M)
PREPASS = ("python3 ws.py selftest", "python3 ws.py check", "python3 -m unittest discover -b tests")
WARNING = re.compile(r"(?i)\bwarn(?:ing)?s?\b")
ERROR = re.compile(r"(?i)\b(?:error|fail(?:ed|ure|s)?)\b")


class ReviewError(dispatches.DispatchError):
    pass


def _matches(path, entries):
    for entry in entries:
        if entry.endswith("/") and path.startswith(entry):
            return True
        if not entry.endswith("/") and fnmatch.fnmatchcase(path, entry):
            return True
    return False


def _config(manifest):
    return next((e for e in manifest.get("parts", []) if e.get("use") == "review_gate"), {})


def machinery(manifest):
    entry = next((e for e in manifest.get("parts", []) if e.get("use") == "direct_push"), {})
    return [m for m in entry.get("machinery", []) if isinstance(m, str)]


def changes(repository, base, tip):
    """[(status, path, gitlink, old, new)] for each path the range changes, a rename as a delete and an add; old and
    new are the blobs, or for a gitlink the pinned commits."""
    out = dispatches._git(repository, "diff", "--raw", "--no-abbrev", "--no-renames", "--ignore-submodules=none", "-z", base,
                          tip)
    found, pieces = [], out.split("\0")
    for index in range(0, len(pieces) - 1, 2):
        meta, path = pieces[index], pieces[index + 1]
        if not meta.startswith(":"):
            continue
        fields = meta[1:].split()
        found.append((fields[4][0], path, "160000" in (fields[0], fields[1]), fields[2], fields[3]))
    return found


def classify(path, gitlink, machinery_paths):
    if path.startswith(OWN_RECORDS):
        return "own"
    if gitlink:
        return "pin"
    if _matches(path, TESTS):
        return "test"
    if path.startswith("src/"):
        return "code"
    if _matches(path, machinery_paths):
        return "machinery"
    return "page"


def changes_gate(paths, gates=GATES):
    return [p for p in paths if _matches(p, gates)]


class Planned:
    def __init__(self, label, dimension, tier, why, template, whole_branch=False, base=None, tip=None,
                 repository=None):
        self.label, self.dimension, self.tier, self.why = label, dimension, tier, why
        self.template, self.whole_branch = template, whole_branch
        self.base, self.tip, self.repository = base, tip, repository

    def __repr__(self):
        return f"{self.label} at the {self.tier} tier: {self.why}"


def _added(repository, base, tip, paths):
    if not paths:
        return ""
    return dispatches._git(repository, "diff", "-U0", base, tip, "--", *paths)


def _named_in_pages(repository, tip, paths):
    """{path: page} for each changed path whose path or file name a page under docs/ names, plans and records aside."""
    found = {}
    for path in paths:
        name = path.rsplit("/", 1)[-1]
        done = dispatches._git(repository, "grep", "-l", "-F", "-e", path, "-e", name, tip, "--", "docs",
                               ":(exclude)docs/plans", ":(exclude)docs/records", ":(exclude)docs/milestones",
                               check=False)
        pages = [line.split(":", 1)[-1] for line in done.stdout.splitlines() if line.strip()]
        if pages:
            found[path] = pages[0]
    return found


def pick_full(kinds, adds, drift, triggered):
    """The dimensions of a full round, each with why. kinds: {path: kind}. adds: why the range adds a file or a
    function, or None. drift: {path: page that names it}. triggered: {dimension: why}."""
    rows = {k for k in kinds.values() if k != "own"}
    if not rows or rows == {"page"}:
        return [], "the range changes guidance pages, plans or records only: no dimension starts; the instruction " \
                   "review's trailers hold guidance"
    if rows == {"test"}:
        return [("code", "tests or eval cases only"), ("test adequacy", "tests or eval cases only")], \
            "the range changes tests or eval cases only: code and test adequacy"
    if rows == {"pin"}:
        return [("code", "a pin bump only, over the pinned repository's range")], \
            "the range changes a pin under src/ only: code, over the pinned repository's range between the pins"
    why = "the range changes machinery or code" if rows <= {"machinery", "code"} else \
        f"the range mixes rows ({', '.join(sorted(rows))})"
    picked = [(d, why) for d in FOUR]
    if adds:
        picked.append(("reuse", adds))
    if drift:
        path, page = next(iter(sorted(drift.items())))
        more = f" and {len(drift) - 1} more" if len(drift) > 1 else ""
        picked.append(("docs drift", f"{page} names {path}{more}"))
    picked += sorted(triggered.items())
    return picked, f"{why}: the four, and each other dimension whose trigger holds"


def triggered(repository, base, tip, kinds, triggers=None):
    found = {}
    for dimension, rule in (triggers or TRIGGERS).items():
        paths = [p for p, k in kinds.items() if k in ("code", "machinery") and _matches(p, rule.get("paths", []))]
        if not paths:
            continue
        if not rule.get("added") and not rule.get("names"):
            found[dimension] = f"the range changes {paths[0]}"
            continue
        if rule.get("names") and any(re.search(rule["names"], p) for p in paths):
            found[dimension] = f"the range changes {next(p for p in paths if re.search(rule['names'], p))}"
            continue
        if rule.get("added"):
            added = [line for line in _added(repository, base, tip, paths).splitlines()
                     if line.startswith("+") and not line.startswith("+++")]
            hit = next((line for line in added if re.search(rule["added"], line)), None)
            if hit:
                found[dimension] = f"a line it adds reads {hit[1:].strip()[:60]!r}"
    return found


def adds_file_or_function(repository, base, tip, found, kinds):
    new = [c[1] for c in found if c[0] == "A" and kinds.get(c[1]) in ("code", "machinery")]
    if new:
        return f"the range adds {new[0]}"
    code = [p for p, k in kinds.items() if k in ("code", "machinery")]
    match = FUNCTION.search(_added(repository, base, tip, code))
    return f"the range adds a function: {match.group(0)[1:].strip()[:60]!r}" if match else None


def plan_round(root, manifest, base, tip, delta_from=None, earlier=(), fixed=None, repository=None):
    """(the sessions a round starts, the line that says why). base: the merge base. delta_from: the reviewed commit a
    delta round starts from. earlier: dimensions with a finding from an earlier round. fixed: rows marked fixed."""
    repository = repository or root
    config = _config(manifest)
    gates = config.get("gates", GATES)
    whole = changes(repository, base, tip)
    paths = [c[1] for c in whole]
    gate = changes_gate(paths, gates)
    recheck_tier = "driver" if gate else "worker"

    def tier_of(dimension):
        return "worker" if dimension in ADVISORY else "driver"

    def template_of(dimension):
        return "advisory-dimension" if dimension in ADVISORY else "review-dimension"

    if delta_from is None:
        kinds = {c[1]: classify(c[1], c[2], machinery(manifest)) for c in whole}
        adds = adds_file_or_function(repository, base, tip, whole, kinds)
        code = [p for p, k in kinds.items() if k in ("code", "machinery")]
        drift = _named_in_pages(repository, tip, code) if code else {}
        picked, why = pick_full(kinds, adds, drift, triggered(repository, base, tip, kinds, config.get("triggers")))
        if set(kinds.values()) - {"own"} == {"pin"}:
            pins = [c for c in whole if c[2]]
            return [Planned(f"code {c[1].rsplit('/', 1)[-1]}", "code", "driver",
                            f"the pin of {c[1]} moves from {c[3][:12]} to {c[4][:12]}", "review-dimension",
                            whole_branch=len(pins) == 1, base=c[3], tip=c[4],
                            repository=pathlib.Path(repository) / c[1]) for c in pins], why
        planned = [Planned(d, d, tier_of(d), reason, template_of(d), whole_branch=(d == "code"), base=base, tip=tip)
                   for d, reason in picked]
        return planned, why
    if dispatches._git(repository, "merge-base", "--is-ancestor", delta_from, tip, check=False).returncode != 0:
        raise ReviewError(f"{delta_from} is not an ancestor of the tip {tip[:12]}, so a delta round cannot start "
                          f"from it; run a full round")
    delta = [c[1] for c in changes(repository, delta_from, tip)]
    if not delta:
        return [], "the delta changes nothing"
    planned = [Planned("code", "code", "driver", "code over the delta", "review-dimension", base=delta_from, tip=tip)]
    delta_gate = changes_gate(delta, gates)
    if delta_gate:
        planned.append(Planned("security", "security", "driver", f"the delta changes a gate: {delta_gate[0]}",
                               "review-dimension", base=delta_from, tip=tip))
    for dimension in earlier:
        if dimension not in GUIDES:
            raise ReviewError(f'"{dimension}" is not a dimension; they are {", ".join(GUIDES)}')
        if any(p.label == dimension for p in planned):
            continue
        planned.append(Planned(dimension, dimension, tier_of(dimension), "it has a finding from an earlier round",
                               template_of(dimension), base=delta_from, tip=tip))
    if fixed:
        why = f"rows marked fixed; at the {recheck_tier} tier, " + \
              (f"since the range changes a gate: {gate[0]}" if gate else "since the range changes no gate")
        planned.append(Planned("re-check", None, recheck_tier, why, "review-recheck", base=delta_from, tip=tip))
    planned.append(Planned("whole-branch", "code", "driver", "the whole-branch pass at the tip that is to get the mark",
                           "review-dimension", whole_branch=True, base=base, tip=tip))
    return planned, "a delta round: code over the delta, and what the delta and the earlier rounds call for"


def _worktree(repository, root, commit, name):
    place = pathlib.Path(root) / dispatches.WORKTREES / f"prepass-{commit[:12]}-{name}"
    if place.exists():
        dispatches._remove_worktree(repository, place)
    place.parent.mkdir(parents=True, exist_ok=True)
    dispatches._git(repository, "worktree", "add", "--detach", "-q", str(place), commit)
    return place


def _run(command, cwd, timeout=1800):
    argv = shlex.split(command)
    if argv and argv[0] in ("python3", "python"):
        argv[0] = sys.executable
    try:
        done = subprocess.run(argv, cwd=str(cwd), capture_output=True, text=True, encoding="utf-8", errors="replace",
                              timeout=timeout, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as error:
        return 2, str(error)
    return done.returncode, done.stdout + done.stderr


def compare(base, tip):
    """New problems at the tip: for each command, (exit code, output) at the base and at the tip. A command that
    passes at the base and fails at the tip is a new error, and so is one that fails at both with more error lines;
    more warning lines at the tip are a new warning."""
    found = []
    for command, (base_code, base_out) in base.items():
        tip_code, tip_out = tip[command]
        base_errors, tip_errors = len(ERROR.findall(base_out)), len(ERROR.findall(tip_out))
        if tip_code != 0 and (base_code == 0 or tip_errors > base_errors):
            found.append(f"{command}: a new error, exit {tip_code} at the tip and {base_code} at the base")
        if len(WARNING.findall(tip_out)) > len(WARNING.findall(base_out)):
            found.append(f"{command}: a new warning, {len(WARNING.findall(tip_out))} warning lines at the tip and "
                         f"{len(WARNING.findall(base_out))} at the base")
    return found


def prepass(root, repository, base, tip, commands):
    places = {}
    try:
        for name, commit in (("base", base), ("tip", tip)):
            places[name] = _worktree(repository, root, commit, name)
        results = {}
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            jobs = {name: {c: pool.submit(_run, c, places[name]) for c in commands} for name in places}
            for name, by_command in jobs.items():
                results[name] = {c: job.result() for c, job in by_command.items()}
        return compare(results["base"], results["tip"])
    finally:
        for place in places.values():
            dispatches._remove_worktree(repository, place)


def inputs_for(item, request, plan, path, reuse, fixed):
    if item.template == "review-recheck":
        return {"rows": fixed, "base commit": item.base, "tip commit": item.tip}
    return {"dimension": item.dimension, "guide": GUIDES[item.dimension], "base commit": item.base,
            "tip commit": item.tip, "request text": request, "plan": plan, "path": path, "reuse line": reuse}


def run_round(root, request, plan="none", path="other", reuse="none", base=None, delta_from=None, earlier=(),
              fixed=None, dry_run=False, adapter=None, limit=dispatches.LIMIT, prepass_commands=None, out=print):
    root = pathlib.Path(root).resolve()
    manifest = partlib.load_manifest(root)
    branch = dispatches.branch_of(root)
    tip = dispatches._git(root, "rev-parse", "HEAD").strip()
    if base is None:
        done = dispatches._git(root, "merge-base", "origin/main", tip, check=False)
        if done.returncode != 0:
            raise ReviewError("no merge base with origin/main; fetch it, or give --base")
        base = done.stdout.strip()
    else:
        base = dispatches._git(root, "rev-parse", "--verify", f"{base}^{{commit}}").strip()
    planned, why = plan_round(root, manifest, base, tip, delta_from, earlier, fixed)
    out(f"Round at {tip[:12]} on {branch}, base {base[:12]}: {why}.")
    for item in planned:
        out(f"  {item.label}, {item.tier} tier: {item.why}")
    count, (limit_cap, where) = dispatches.used(root, branch, tip), dispatches.cap(root, branch, manifest)
    out(f"Sessions: {count} of {limit_cap} used ({where}); this round starts {len(planned)}.")
    if not planned or dry_run:
        return 0
    if count + len(planned) > limit_cap:
        raise ReviewError(f"the branch {branch} has used {count} of its {limit_cap} review sessions, and this round "
                          f"needs {len(planned)}, so none starts. The loop stops for the person, who raises the cap "
                          f"for this branch with `python3 ws.py review cap N` from a terminal, or ends the review")
    commands = prepass_commands if prepass_commands is not None else _config(manifest).get("prepass", PREPASS)
    if commands:
        problems = prepass(root, root, base, tip, commands)
        if problems:
            out("The pre-pass found new problems at the tip, so the round stops and no session starts:")
            for problem in problems:
                out(f"  {problem}")
            return 1
        out("Pre-pass: no new error or warning at the tip.")

    def one(item, retry=False):
        record = dispatches.dispatch(root, item.template, item.tier,
                                     inputs_for(item, request, plan, path, reuse, fixed), label=item.label,
                                     whole_branch=item.whole_branch, base=base, adapter=adapter, limit=limit,
                                     repository=item.repository,
                                     manifest=manifest, round_name=f"{'delta' if delta_from else 'full'}-{tip[:12]}")
        if record["outcome"] == "no-closed-report" and not retry:
            return one(item, retry=True)
        return record

    with concurrent.futures.ThreadPoolExecutor(len(planned)) as pool:
        results = list(pool.map(one, planned))
    for record in results:
        out(f"  {dispatches.describe(record)}")
    open_ones = [r["label"] for r in results if r["outcome"] != dispatches.CLOSED]
    out(f"Not complete: {', '.join(open_ones)}" if open_ones else "Every session closed its report.")
    out(f"Sessions: {dispatches.used(root, branch, tip)} of {limit_cap}.")
    return 1 if open_ones else 0


def status(root, branch=None, tip=None, out=print):
    """The tip's review status, `reviewed`, `delta`, `rebased` or `none` (wslib/mark.py), and the branch's review
    sessions against its cap. With --branch and no --tip, the sessions alone: the status is of a commit."""
    from . import mark as marks
    root = pathlib.Path(root).resolve()
    if tip or not branch:
        found = marks.status(root, tip or "HEAD")
        named = f" from {found['path']}" if found["path"] else ""
        out(f"Status: {found['answer']}{named}: {found['why']}.")
        for path, why in found["forged"]:
            out(f"  {path} does not stand: {why}")
    tip = None if branch else dispatches._git(root, "rev-parse", "HEAD").strip()
    branch = branch or dispatches.branch_of(root)
    found = dispatches.records(root, branch)
    count, (limit_cap, where) = dispatches.used(root, branch, tip), dispatches.cap(root, branch)
    out(f"Sessions: {count} of {limit_cap} on {branch} ({where}).")
    for record in found:
        out(f"  {record['tip'][:12]} {dispatches.describe(record)}{'' if record.get('counts') else ', not counted'}")
    return 0


AGENT_MARKERS = ("CLAUDECODE", dispatches.ENVIRONMENT)   # set in an agent tool's shell, and in a dispatched session


def not_a_person(stdin, environ, what="raises the cap"):
    """Why the caller is not a person at a terminal, or None. A person runs a person's command, such as raising a
    branch's cap or closing the edit ledger, from a terminal; an agent tool's shell has no terminal on standard
    input, and Claude Code and a dispatch mark their sessions. The `person_only` hook refuses the same commands
    before they run (M4 slice G4)."""
    marked = [name for name in AGENT_MARKERS if environ.get(name)]
    if marked:
        return f"{marked[0]} is set, so this runs in an agent's session; a person {what} from a terminal"
    try:
        terminal = stdin.isatty()
    except (AttributeError, ValueError, OSError):
        terminal = False
    if not terminal:
        return f"standard input is not a terminal; a person {what} from a terminal"
    return None


def command(root, args):
    if args.review_command == "collect":
        from . import collect as collects
        completion = collects.collect(root, base=args.base, tip=args.tip, branch=args.branch,
                                      carry=getattr(args, "carry", None))
        collects.report(completion)
        return 0 if completion["complete"] else 1
    if args.review_command == "status":
        return status(root, args.branch, getattr(args, "tip", None))
    if args.review_command in ("mark", "accept", "gate"):
        from . import mark as marks
        if args.review_command == "mark":
            marks.write(root, tip=args.tip)
            return 0
        if args.review_command == "accept":
            refused = not_a_person(sys.stdin, os.environ, "accepts a rebased mark")
            if refused:
                raise ReviewError(refused)
            marks.accept(root)
            return 0
        if args.from_base:
            code, output = marks.run_from_base(root, args.base, ["review", "gate", "--base", args.base,
                                                                 "--head", args.head]
                                               + (["--publishing"] if args.publishing else [])
                                               + (["--ready"] if args.ready else []))
            print(output)
            return code
        code, lines = marks.gate(root, args.base, args.head, publishing=args.publishing, ready=args.ready)
        for line in lines:
            print(line)
        print("The review gate passes." if code == 0 else "The review gate refuses.")
        return code
    if args.review_command == "cap":
        refused = not_a_person(sys.stdin, os.environ)
        if refused:
            raise ReviewError(refused)
        branch = args.branch or dispatches.branch_of(root)
        path = dispatches.raise_cap(pathlib.Path(root).resolve(), branch, args.count)
        print(f"The cap for {branch} is now {args.count} review sessions, in {path.relative_to(root).as_posix()}.")
        return 0
    fixed = None
    if args.fixed:
        fixed = args.fixed
    return run_round(root, args.request, plan=args.plan, path=args.path, reuse=args.reuse, base=args.base,
                     delta_from=args.delta_from, earlier=tuple(args.earlier or ()), fixed=fixed, dry_run=args.dry_run)
