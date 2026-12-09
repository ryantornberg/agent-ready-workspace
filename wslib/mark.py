"""The review mark: `python3 ws.py review mark`, `review status`, `review accept` and `review gate`. M4 slice L3.

A review mark is a record that a review completed on one commit's content. It is a JSON file,
docs/records/reviews/marks/<branch>/<tip>.json, keyed by the reviewed commit and by the branch's patch id, which
here is the mark's fingerprint. It names the completion record and the findings record it was written from, with a
hash of each, so a mark with no completion record behind it reads `none`. It is not signed: it shows that a review
ran on this content, not who ran it (decision 0021).

`review mark` refuses unless all of these hold: the tree is clean but for the record paths; the reviewed commit is
the remote's tip, or an ancestor of it whose later commits change only record paths; a findings record names the
reviewed commit; its completion record is complete, with a whole-branch pass; no row of a blocking severity, from
any round, is still open, a duplicate counted at the stricter severity; no row marked fixed lacks its re-check; the
findings record holds every row the completion record counts, as the collector wrote it; every declined security or
architecture finding names a tracker key with a quote or a comment id, or an acceptance with initials and an ISO
date; every row settled by a change names a check that fails without it; every declined row names where the defect now
lives, as HEAD holds it; every deferred row names an open row of the defect register at HEAD, and a deferred
security or architecture finding, or a deferred blocker from any round, also the basis a decline of it needs; and
every dispatch record of the branch in the range was collected. It has no mode that takes the caller's word: it reads the completion
record, which only the collector writes, from transcripts.

`review status` answers `reviewed`, the tip holds a mark, or every commit after a marked one changes only record
paths or merges main with no conflict resolved; `delta`, an ancestor holds the mark and a later commit changes
something else; `rebased`, a commit the tip's history does not reach holds a mark with the tip's fingerprint; or
`none`. A forged mark reads `none`: one edited by hand, copied from another commit or branch, or with no completion
record behind it. A person accepts a `rebased` mark with `review accept`, from a terminal.

`review gate --base B --head H` is the check CI, `ws.py ready` and `ws.py merge` run: when the range from the merge
base to H changes a machinery path, as B's manifest lists them, or code under src/, H must read `reviewed` and its
fingerprint must match the mark's. It reads every record from H's tree, never the working copy. `run_from_base`
runs it with the engine as the base commit holds it, so a change that weakens the gate is judged by the gate it
would replace.

Record paths, which no fingerprint holds and which a later commit may change while the mark stands: LEFT_OUT.
"""
import datetime
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

import fnmatch
import importlib

from .dispatch_template import DispatchError


class _Later:
    """A module imported the first time it is used: the review gate's hook reads marks with neither the collector
    nor the dispatch loaded, so a `gh pr create` costs no more than it must (M4 slice L3, round 4)."""

    def __init__(self, name):
        self._name, self._module = name, None

    def __getattr__(self, attr):
        if self._module is None:
            self._module = importlib.import_module(self._name, __package__)
        return getattr(self._module, attr)


collects = _Later(".collect")
dispatches = _Later(".dispatch")
COMPLETIONS = "docs/records/reviews/completions"       # as wslib/collect.py names them; a test holds them equal
FINDINGS = "docs/records/reviews/findings"

MARKS = "docs/records/reviews/marks"
LEFT_OUT = ("docs/records/", "docs/plans/", "evals/runs/")
WORKFLOWS = ".github/workflows/"
CODE = "src/"
ANSWERS = ("reviewed", "delta", "rebased", "none")
BASIS = ("unsigned: written by ws.py review mark from a completion record the collector wrote from the reviewers' "
         "transcripts; it shows that a review ran on this content, not who ran it")
SHA = re.compile(r"[0-9a-f]{40}")
# A declined security or architecture finding names one of these (M4 plan, L3; the maintainer's rule).
BASIS_DIMENSIONS = ("security", "architecture")
TRACKER_KEY = re.compile(r"\b[A-Z][A-Z0-9_]+-\d+\b|\b[\w.-]+/[\w.-]+#\d+\b|(?<![\w/])#\d+\b")
QUOTE = re.compile(r"\"[^\"]{8,}\"|“[^”]{8,}”")
COMMENT = re.compile(r"(?i)\bcomment(?:\s+id)?\s*[:#]?\s*\d+\b|#issuecomment-\d+|#note_\d+")
ACCEPTED = re.compile(r"(?i:accepted)\s+by\s+([A-Z]{2,4})\b\D{0,8}?(\d{4}-\d{2}-\d{2})\b")


class MarkError(DispatchError):
    pass


# ---------------------------------------------------------------- git

def _git(repo, *args, check=True):
    done = subprocess.run(["git", "-C", str(repo), "-c", "core.quotePath=false", *args], capture_output=True,
                          text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    if check and done.returncode != 0:
        raise DispatchError(f"git {' '.join(args)} failed: {done.stderr.strip() or done.stdout.strip()}")
    return done.stdout if check else done


def _slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "x"


def _matches(path, entries):
    """As wslib/review.py matches a path against the machinery list."""
    for entry in entries:
        if entry.endswith("/") and path.startswith(entry):
            return True
        if not entry.endswith("/") and fnmatch.fnmatchcase(path, entry):
            return True
    return False


def _ok(repo, *args):
    return _git(repo, *args, check=False).returncode == 0


def _rev(repo, ref):
    done = _git(repo, "rev-parse", "--verify", "-q", f"{ref}^{{commit}}", check=False)
    return done.stdout.strip() if done.returncode == 0 and done.stdout.strip() else None


def is_ancestor(repo, older, newer):
    return _ok(repo, "merge-base", "--is-ancestor", older, newer)


def main_ref(repo, given=None):
    """The commit that stands for main: the one given; else origin/main and main, the later when one holds the
    other, as after a local merge not yet pushed, and origin/main when they part."""
    if given:
        return _rev(repo, given)
    remote, local = _rev(repo, "refs/remotes/origin/main"), _rev(repo, "refs/heads/main")
    if remote and local and remote != local and is_ancestor(repo, remote, local):
        return local
    return remote or local


def merge_base(repo, main, tip):
    done = _git(repo, "merge-base", main, tip, check=False) if main else None
    return done.stdout.strip() if done is not None and done.returncode == 0 and done.stdout.strip() else None


def left_out(path):
    return path.startswith(LEFT_OUT)


def changed(repo, base, tip):
    """Each path the range changes, a rename as its old and its new path."""
    out = _git(repo, "diff", "--name-only", "--no-renames", "--ignore-submodules=none", "-z", base, tip)
    return [p for p in out.split("\0") if p]


def machinery_of(manifest):
    entry = next((e for e in (manifest or {}).get("parts", []) if e.get("use") == "direct_push"), {})
    return [m for m in entry.get("machinery", []) if isinstance(m, str)]


def needing(paths, machinery):
    """The paths that make a range need a mark: a machinery path, code under src/, a pin, or .gitmodules, which
    decides how git reads a pin. A record path never does."""
    return [p for p in paths if not left_out(p) and (p.startswith(CODE) or p == ".gitmodules"
                                                       or _matches(p, machinery))]


_FINGERPRINTS = {}       # (repo, base, tip) -> fingerprint, within one process: commits do not change


def fingerprint(repo, base, tip):
    key = (str(repo), base, tip)
    if SHA.fullmatch(base or "") and SHA.fullmatch(tip or "") and key in _FINGERPRINTS:
        return _FINGERPRINTS[key]
    found = _fingerprint(repo, base, tip)
    if SHA.fullmatch(base or "") and SHA.fullmatch(tip or ""):
        _FINGERPRINTS[key] = found
    return found


def _fingerprint(repo, base, tip):
    """The branch's patch from base to tip, leaving out the record paths, taken without context lines or line
    numbers, so a clean merge from main, or a rebase onto it, that keeps the branch's own lines keeps it. A binary
    file counts by its new content; a mode change and a pinned repository's commit count too."""
    excludes = [f":(exclude){p.rstrip('/')}" for p in LEFT_OUT]
    common = ("-c", "diff.noprefix=false", "-c", "diff.mnemonicPrefix=false", "-c", "diff.relative=false")
    out = _git(repo, *common, "diff", "--raw", "--no-abbrev", "-p", "-U0", "--no-renames", "--ignore-submodules=none",
               "--no-color",
               "--no-ext-diff", "--no-textconv", "--diff-algorithm=myers", "--src-prefix=a/", "--dst-prefix=b/",
               base, tip, "--", ".", *excludes)
    raw, lines, in_hunk, binary, path = {}, [], False, set(), None
    for line in out.split("\n"):
        if line.startswith(":") and "\t" in line and not lines:
            meta, name = line[1:].split("\t", 1)
            raw[name] = meta.split()
        elif line.startswith("diff --git "):
            in_hunk, path = False, None
            lines.append(line)
        elif line.startswith("+++ b/") and not in_hunk:
            path = line[6:]
        elif line.startswith("Binary files ") and not in_hunk:
            binary.add(line)
            lines.append(line)
        elif line.startswith("@@"):
            in_hunk = True
        elif in_hunk and line[:1] in ("+", "-", "\\"):
            lines.append(line)
    entries = []
    for name, (old_mode, new_mode, _, new_blob, status) in raw.items():
        shown = any(f" b/{name} differ" in line for line in binary)
        entries.append(f"{status} {old_mode} {new_mode} {name}" + (f" {new_blob}" if shown else ""))
    text = "\n".join(sorted(entries)) + "\n\0\n" + "\n".join(lines)
    return hashlib.sha256(text.encode("utf-8", "surrogateescape")).hexdigest()


# ---------------------------------------------------------------- where the records are read

def _batch(repo, names):
    """{name: text or None} for each object name, such as COMMIT:PATH, read in one `git cat-file --batch`."""
    if not names:
        return {}
    done = subprocess.run(["git", "-C", str(repo), "cat-file", "--batch"], input="".join(f"{n}\n" for n in names)
                          .encode("utf-8"), capture_output=True, stdin=None)
    found, data, at = {}, done.stdout, 0
    for name in names:
        end = data.find(b"\n", at)
        header = data[at:end].decode("utf-8", "replace").split() if end >= 0 else []
        at = end + 1
        if len(header) == 3 and header[1] == "blob" and header[2].isdigit():
            size = int(header[2])
            found[name] = data[at:at + size].decode("utf-8", "replace")
            at += size + 1
        else:
            found[name] = None
            if len(header) == 3 and header[2].isdigit():
                at += int(header[2]) + 1
    return found


class Source:
    """The review records as one commit's tree holds them, or, with no commit, as the working copy holds them now."""

    def __init__(self, repo, commit=None):
        self.repo, self.commit = pathlib.Path(repo), commit
        self._cache = {}

    def fetch(self, paths):
        """Read each path at once, so a commit's records take one git process."""
        wanted = [p for p in paths if isinstance(p, str) and p not in self._cache]
        if self.commit is not None and wanted:
            found = _batch(self.repo, [f"{self.commit}:{p}" for p in wanted])
            for path in wanted:
                self._cache[path] = found.get(f"{self.commit}:{path}")

    def read(self, path):
        if path in self._cache:
            return self._cache[path]
        if self.commit is None:
            try:
                text = (self.repo / path).read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                text = None
            self._cache[path] = text
        else:
            self.fetch([path])
        return self._cache[path]

    def files(self, folder):
        if self.commit is None:
            base = self.repo / folder
            return sorted(p.relative_to(self.repo).as_posix() for p in base.glob("**/*") if p.is_file()) \
                if base.is_dir() else []
        done = _git(self.repo, "ls-tree", "-r", "-z", "--name-only", self.commit, "--", folder, check=False)
        return sorted(p for p in done.stdout.split("\0") if p) if done.returncode == 0 else []


def text_hash(text):
    """A record's hash, its line endings read as LF, so a checkout that writes CRLF reads the same hash."""
    return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()


def mark_path(branch, tip):
    return f"{MARKS}/{_slug(branch)}/{tip[:12]}.json"


class _CatFile:
    """One `git cat-file --batch` process asked in rounds: a request, then requests that depend on its answer."""

    def __init__(self, repo):
        self.process = subprocess.Popen(["git", "-C", str(repo), "cat-file", "--batch"], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)

    def ask(self, names):
        """{name: (type, bytes) or None} for each object name."""
        import threading
        data = "".join(f"{n}\n" for n in names).encode("utf-8")

        def feed():          # from a thread of its own: written whole first, a full pipe each way would hang both
            try:
                self.process.stdin.write(data)
                self.process.stdin.flush()
            except OSError:
                pass
        writer = threading.Thread(target=feed)
        writer.start()
        found = {}
        for name in names:
            header = self.process.stdout.readline().decode("utf-8", "replace").split()
            if len(header) == 3 and header[2].isdigit():
                data = self.process.stdout.read(int(header[2]) + 1)[:-1]
                found[name] = (header[1], data)
            else:
                found[name] = None
        writer.join()
        return found

    def close(self):
        try:
            self.process.stdin.close()
            self.process.wait(10)
        except (OSError, subprocess.TimeoutExpired):
            self.process.kill()


def _entries(tree):
    """[(mode, name, sha)] of a raw tree object."""
    found, at = [], 0
    while at < len(tree):
        space, nul = tree.index(b" ", at), tree.index(b"\0", at)
        found.append((tree[at:space].decode(), tree[space + 1:nul].decode("utf-8", "replace"), tree[nul + 1:nul + 21].hex()))
        at = nul + 21
    return found


def _read_store(source):
    """Fill the source's cache with every mark at its commit, and each mark's completion and findings records, in
    one cat-file process: the store's tree, its folders' trees, then the files (perf round 2). False when it cannot."""
    if source.commit is None:
        return False
    cat = _CatFile(source.repo)
    try:
        store = cat.ask([f"{source.commit}:{MARKS}"])[f"{source.commit}:{MARKS}"]
        paths = []
        if store and store[0] == "tree":
            folders = [(name, sha) for mode, name, sha in _entries(store[1]) if mode == "40000"]
            answers = cat.ask([sha for _, sha in folders])
            for name, sha in folders:
                tree = answers.get(sha)
                if tree and tree[0] == "tree":
                    paths += [f"{MARKS}/{name}/{file}" for mode, file, _ in _entries(tree[1]) if mode != "40000"]
        paths = [p for p in paths if re.fullmatch(rf"{MARKS}/[^/]+/[0-9a-f]{{12}}\.json", p)]
        beside = [f"{root}/{p[len(MARKS) + 1:-len('.json')]}{ext}" for p in paths
                  for root, ext in ((COMPLETIONS, ".json"), (FINDINGS, ".md"))]
        answers = cat.ask([f"{source.commit}:{p}" for p in paths + beside])
        for path in paths + beside:
            got = answers.get(f"{source.commit}:{path}")
            source._cache[path] = got[1].decode("utf-8", "replace") if got and got[0] == "blob" else None
        source._listed = paths
        return True
    except (OSError, ValueError):
        return False
    finally:
        cat.close()


def marks(source):
    """[(path, mark or None)] of every file in the mark's store."""
    found = []
    if getattr(source, "_listed", None) is not None or _read_store(source):
        for path in source._listed:
            try:
                data = json.loads(source.read(path) or "")
            except ValueError:
                data = None
            found.append((path, data if isinstance(data, dict) else None))
        return found
    paths = [p for p in source.files(MARKS) if re.fullmatch(rf"{MARKS}/[^/]+/[0-9a-f]{{12}}\.json", p)]
    beside = [f"{root}/{p[len(MARKS) + 1:-len('.json')]}{ext}" for p in paths
              for root, ext in ((COMPLETIONS, ".json"), (FINDINGS, ".md"))]
    source.fetch(paths + beside)     # each mark's completion and findings records in the same git call (perf, round 4)
    for path in paths:
        try:
            data = json.loads(source.read(path) or "")
        except ValueError:
            data = None
        found.append((path, data if isinstance(data, dict) else None))
    return found


# ---------------------------------------------------------------- reading a mark

def verify(repo, source, path, mark, depth=0):
    """Why this mark does not stand, or None. A forged mark does not stand: one whose fields do not fit the
    commit it names, one in a place no mark of that branch and commit is kept, or one whose completion record or
    findings record is missing or is not the one it was written from."""
    if not isinstance(mark, dict) or mark.get("version") != 1:
        return "it is not a mark this engine reads"
    tip, branch, base = mark.get("tip"), mark.get("branch"), mark.get("base")
    if not (isinstance(tip, str) and SHA.fullmatch(tip) and isinstance(base, str) and SHA.fullmatch(base)
            and isinstance(branch, str) and branch and isinstance(mark.get("fingerprint"), str)):
        return "it lacks a tip, a base, a branch or a fingerprint"
    if path != mark_path(branch, tip):
        return f"it is not where a mark of {branch} at {tip[:12]} is kept, {mark_path(branch, tip)}: copied from " \
               f"another commit or branch"
    accepted = mark.get("accepted")
    if accepted is not None:
        if depth or not isinstance(accepted, dict) or not isinstance(accepted.get("from"), str):
            return "its acceptance names no mark it was accepted from"
        origin = accepted["from"]
        try:
            earlier = json.loads(source.read(origin) or "")
        except ValueError:
            earlier = None
        why = verify(repo, source, origin, earlier, depth=1)
        if why:
            return f"the mark it was accepted from, {origin}, does not stand: {why}"
        if earlier.get("fingerprint") != mark["fingerprint"]:
            return f"its fingerprint is not the one of the mark it was accepted from, {origin}"
        for key in ("completion_record", "completion_sha256", "findings_record", "findings_sha256"):
            if mark.get(key) != earlier.get(key):
                return f"its {key} is not the one of the mark it was accepted from"
        reviewed = earlier["tip"]
    else:
        reviewed = tip
    completion_path = mark.get("completion_record")
    source.fetch([completion_path, mark.get("findings_record")])
    if completion_path != f"{COMPLETIONS}/{_slug(mark['branch'] if accepted is None else earlier['branch'])}/{reviewed[:12]}.json":
        return "it names a completion record the collector would not have written for its commit"
    text = source.read(completion_path)
    if text is None:
        return f"no completion record is behind it: {completion_path} is missing"
    if text_hash(text) != mark.get("completion_sha256"):
        return f"its completion record, {completion_path}, is not the one it was written from"
    try:
        completion = json.loads(text)
    except ValueError:
        return f"its completion record, {completion_path}, is not JSON"
    if completion.get("tip") != reviewed or completion.get("complete") is not True or \
            not completion.get("whole_branch_pass"):
        return f"its completion record, {completion_path}, is not a complete review of {reviewed[:12]}"
    findings_path = mark.get("findings_record")
    findings = source.read(findings_path) if isinstance(findings_path, str) else None
    if findings is None:
        return f"its findings record, {findings_path}, is missing"
    if text_hash(findings) != mark.get("findings_sha256"):
        return f"its findings record, {findings_path}, changed after the mark was written"
    if f"### Review of {reviewed}" not in findings.replace("\r\n", "\n").split("\n"):
        return f"its findings record does not name {reviewed[:12]}"
    try:
        mine = fingerprint(repo, base, tip)
    except DispatchError:
        return f"it names {base[:12]} or {tip[:12]}, which this clone does not hold as commits"
    if mine != mark["fingerprint"]:
        return f"its fingerprint does not match the change from {base[:12]} to {tip[:12]}: edited by hand"
    return None


def _history(repo, tip, exclude):
    """{"order": newest first, "parents": {sha: [...]}, "names": {sha: [paths]}} of the commits the tip holds and
    `exclude` does not, in one git log: the span the status reads, and what each commit changes (round 4)."""
    out = _git(repo, "log", "--no-renames", "--ignore-submodules=none", "--format=%x01%H %P", "--name-only", tip,
               *([f"^{exclude}"] if exclude else []), check=False)
    found = {"order": [], "parents": {}, "names": {}}
    for line in out.stdout.splitlines() if out.returncode == 0 else ():
        if line.startswith("\x01"):
            sha, *parents = line[1:].split()
            found["order"].append(sha)
            found["parents"][sha], found["names"][sha] = parents, []
        elif line.strip() and found["order"]:
            found["names"][found["order"][-1]].append(line)
    return found


def walk(repo, start, tip, main=None, history=None):
    """(True, why) when every commit after start, on the tip's first-parent line, changes only record paths or merges
    main with no conflict resolved and nothing changed beyond what main brings; else (False, the first commit that
    does not)."""
    if start == tip:
        return True, "the mark is at the tip"
    if history is not None and tip in history["parents"]:
        lines, names, commit = [], history["names"], tip
        while commit in history["parents"] and commit != start:
            lines.append([commit, *history["parents"][commit]])
            commit = history["parents"][commit][0] if history["parents"][commit] else None
        if lines and lines[-1][1:2] == [start]:
            return _walk_lines(repo, start, lines, names, main)
    out = _git(repo, "log", "--first-parent", "--no-renames", "--ignore-submodules=none", "--format=%x01%H %P",
               "--name-only", f"{start}..{tip}",
               check=False)
    lines, names = [], {}
    for line in out.stdout.splitlines() if out.returncode == 0 else ():
        if line.startswith("\x01"):
            lines.append(line[1:].split())
            names[lines[-1][0]] = []
        elif line.strip() and lines:
            names[lines[-1][0]].append(line)
    if not lines or lines[-1][1:2] != [start]:
        return False, f"the marked commit {start[:12]} is not on the tip's first-parent line"
    return _walk_lines(repo, start, lines, names, main)


def _walk_lines(repo, start, lines, names, main):
    for commit, *parents in reversed(lines):
        short = commit[:12]
        if len(parents) == 1:
            other = [p for p in names[commit] if not left_out(p)]
            if other:
                return False, f"{short} changes {other[0]}, which is not a record path"
        elif len(parents) == 2:
            if not main or not is_ancestor(repo, parents[1], main):
                return False, f"{short} is a merge of a commit main does not hold"
            done = _git(repo, "merge-tree", "--write-tree", "--no-messages", parents[0], parents[1], check=False)
            if done.returncode == 1:
                return False, f"{short} merges main and resolves a conflict"
            if done.returncode != 0 or not done.stdout.split():
                return False, f"git could not replay the merge {short}: {done.stderr.strip() or 'no tree'}"
            other = [p for p in _changed_tree(repo, done.stdout.split()[0], commit) if not left_out(p)]
            if other:
                return False, f"{short} merges main and also changes {other[0]}"
        else:
            return False, f"{short} merges more than two commits"
    return True, f"{len(lines)} commit{'s' if len(lines) > 1 else ''} after the mark change only record paths or " \
                 f"merge main with no conflict"


def patch_id(repo, base, tip):
    """git's own patch id of the change from base to tip, the record paths left out: line positions count, so a line
    added in another function is another patch (fix round 1)."""
    excludes = [f":(exclude){p.rstrip('/')}" for p in LEFT_OUT]
    diff = _git(repo, "diff", "--no-renames", "--ignore-submodules=none", "--no-color", "--no-ext-diff", base, tip, "--",
                ".", *excludes)
    done = subprocess.run(["git", "-C", str(repo), "patch-id", "--stable"], input=diff, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    return done.stdout.split()[0] if done.returncode == 0 and done.stdout.split() else None


def _changed_tree(repo, older, newer):
    out = _git(repo, "diff-tree", "-r", "--name-only", "--no-renames", "--ignore-submodules=none", "-z", older, newer)
    return [p for p in out.split("\0") if p]


def status(repo, tip="HEAD", source=None, main=None, base=None, history=None, found=None):
    """{"answer", "mark", "path", "why", "forged": [(path, why)]} for the tip. source: where the records are read,
    the working copy by default. main: the commit that stands for main, origin/main by default. base: the tip's
    merge base with main, when the caller has it. history and found: `_history` and `marks` already read, as the
    hook's fact reads them side by side (perf round 2)."""
    repo = pathlib.Path(repo)
    tip = tip if SHA.fullmatch(tip or "") else _rev(repo, tip)
    if tip is None:
        raise MarkError("no such commit to read a status for")
    source = source or Source(repo)
    main = main if SHA.fullmatch(main or "") else main_ref(repo, main)
    history = history if history is not None else _history(repo, tip, base or main)
    span = set(history["order"]) | {tip}
    found = found if found is not None else marks(source)
    forged, valid = [], {}

    def check(path, mark):
        if path not in valid:
            why = verify(repo, source, path, mark)
            valid[path] = why is None
            if why:
                forged.append((path, why))
        return valid[path]

    order = history["order"]
    position = {sha: index for index, sha in enumerate(order)}
    here = [(p, m) for p, m in found if isinstance(m, dict) and m.get("tip") in span]
    here.sort(key=lambda pm: position.get(pm[1]["tip"], -1))
    for path, mark in here:
        if mark["tip"] == tip and check(path, mark):
            return {"answer": "reviewed", "mark": mark, "path": path, "why": "the tip holds the mark",
                    "forged": forged}
    delta = None
    for path, mark in here:
        if mark["tip"] == tip or not check(path, mark):
            continue
        ok, why = walk(repo, mark["tip"], tip, main, history)
        if ok:
            return {"answer": "reviewed", "mark": mark, "path": path, "why": why, "forged": forged}
        delta = delta or {"answer": "delta", "mark": mark, "path": path, "why": why, "forged": forged}
    if delta:
        return delta
    base = base or merge_base(repo, main, tip)
    mine = fingerprint(repo, base, tip) if base else None
    for path, mark in found:
        if isinstance(mark, dict) and mine and mark.get("fingerprint") == mine and mark.get("tip") not in span \
                and check(path, mark) and patch_id(repo, base, tip) is not None \
                and patch_id(repo, base, tip) == patch_id(repo, mark["base"], mark["tip"]):
            return {"answer": "rebased", "mark": mark, "path": path,
                    "why": f"{mark['tip'][:12]}, which the tip's history does not reach, holds a mark with the tip's "
                           f"fingerprint", "forged": forged}
    for path, mark in found:      # name a forged mark of this tip, so the reader sees why it reads none
        if isinstance(mark, dict) and mark.get("tip") == tip:
            check(path, mark)
        elif mark is None:
            forged.append((path, "it is not a JSON object"))
    return {"answer": "none", "mark": None, "path": None, "why": "no mark stands for the tip or an ancestor",
            "forged": forged}


# ---------------------------------------------------------------- writing a mark

def _reviewed(root, branch, head):
    """The newest commit on HEAD's first-parent line, reached over commits that change only record paths, that has
    a completion record of the branch."""
    commit = head
    while commit:
        if collects.completion_path(root, branch, commit).is_file():
            return commit
        parents = _git(root, "rev-list", "--parents", "-n", "1", commit).split()[1:]
        if len(parents) != 1 or any(not left_out(p) for p in _changed_tree(root, parents[0], commit)):
            return None
        commit = parents[0]
    return None


def _ticket_shown(disposition):
    """True when a decline names a tracker key and shows, by a quote or a comment id, what the ticket says."""
    return bool(TRACKER_KEY.search(disposition) and (QUOTE.search(disposition) or COMMENT.search(disposition)))


def declined_without_basis(row, every_dimension=False):
    """Why a declined security or architecture row's disposition does not hold, or None. every_dimension: judge a
    row of any dimension, as for a blocking row the marked round reported."""
    from .defects import plain
    dimension, disposition = collects.dimension_of(row), plain(row[7])
    if (not every_dimension and dimension not in BASIS_DIMENSIONS) or \
            not disposition.lower().startswith("declined"):
        return None
    accepted = ACCEPTED.search(disposition)
    if accepted:
        try:
            datetime.date.fromisoformat(accepted.group(2))
            return None
        except ValueError:
            return f"row {row[0]} is a declined {dimension} finding whose acceptance date, {accepted.group(2)}, " \
                   f"is not a date"
    if _ticket_shown(disposition):
        return None
    if TRACKER_KEY.search(disposition):
        return (f"row {row[0]} is a declined {dimension} finding that names a tracker key, and shows by no quote and "
                f"no comment id that the ticket will remove the finding")
    return (f"row {row[0]} is a declined {dimension} finding with neither a tracker key nor an acceptance with a "
            f"developer's initials and an ISO date, such as: declined: wslib/calc.py defines it so; accepted by AB "
            f"2026-11-30")



def deferred_without_basis(row, found, blocking=False):
    """Why a deferred row lacks the basis a decline of it would need, or None. A deferral names an open register row,
    which the author's agent can write; so a deferred security or architecture finding, or a deferred blocker from
    any round (blocking), also names a tracker key with a quote or a comment id, or an acceptance with a person's
    initials and an ISO date, as a declined one does (the review of c035272, row 86). The register row's quoted
    Where cell is not the ticket's quote. found: `defects.register`'s answer."""
    from . import defects
    dimension, disposition = collects.dimension_of(row), defects.plain(row[7])
    if not disposition.lower().startswith("deferred") or not (blocking or dimension in BASIS_DIMENSIONS):
        return None
    what = "blocker" if blocking and dimension not in BASIS_DIMENSIONS else f"{dimension} finding"
    accepted = ACCEPTED.search(disposition)
    if accepted:
        try:
            datetime.date.fromisoformat(accepted.group(2))
            return None
        except ValueError:
            return f"row {row[0]} is a deferred {what} whose acceptance date, {accepted.group(2)}, is not a date"
    rest = disposition
    for cell in defects.quoted(disposition, found["open"] | found["closed"]):
        rest = rest.replace(f'"{cell}"', "").replace(f"\u201c{cell}\u201d", "")
    if _ticket_shown(rest):
        return None
    return (f"row {row[0]} is a deferred {what}: a deferral of one needs the basis a decline needs, a tracker key with "
            f"a quote from the ticket or a comment id, or an acceptance with a person's initials and an ISO date, "
            f"such as: deferred: defect register row \"calc.py, add\"; accepted by AB 2026-11-30")


TEST_NAME = re.compile(r"\b(test_\w+)")
CLASS_NAME = re.compile(r"\b([A-Z]\w*Tests?)\b")
PART_NAME = re.compile(r"`([a-z][a-z0-9_]*)(?:#([^`]*))?`")
COMMAND = re.compile(r"`(?:python3|git|grep|rg) [^`]+`")
NAMED = re.compile(r"[^\s:,;=*|<>()\[\]\"'`\u2018\u2019\u201c\u201d\u2013\u2014]+")     # a word that may be a path
DECLINE = ("decline it with a tracker key and a quote or comment id, or a person's initials and an ISO date, and name the "
           "committed file or register row that holds it; a security or architecture finding's ticket is its own place")


class Held:
    """The paths HEAD holds: each file, each folder above one, and each file a pinned repository holds at the commit
    HEAD pins, when that repository is checked out here. A path only the working copy has, such as a record or a plan
    left uncommitted or an ignored file, is not one: the mark's clean-tree check does not see it."""

    def __init__(self, root):
        self.root, self.files, self.pins = pathlib.Path(root), set(), {}
        for entry in _git(root, "ls-tree", "-r", "-z", "HEAD").split("\0"):
            about, _, path = entry.partition("\t")
            if path:
                self.files.add(path)
                if about.startswith("160000 "):
                    self.pins[path] = about.split()[2]
        self.folders = {str(above) for p in self.files for above in pathlib.PurePosixPath(p).parents if str(above) != "."}

    def pin(self, path):
        """The pin HEAD holds that the path is under, or None."""
        return next((pin for pin in self.pins if path.startswith(f"{pin}/")), None)

    def _pinned(self, path):
        pin = self.pin(path)
        return pin is not None and (self.root / pin).is_dir() and \
            _git(self.root / pin, "cat-file", "-e", f"{self.pins[pin]}:{path[len(pin) + 1:]}", check=False).returncode == 0

    def words(self, text):
        """(path, whether it was written with a slash) for each word of the text, an anchor after a path dropped."""
        for word in NAMED.findall(text):
            word = word.split("#")[0].rstrip(".!?")
            if word:
                yield str(pathlib.PurePosixPath(word)), "/" in word

    def named(self, text):
        """The paths the text names that HEAD holds, as written relative to the top. A folder counts when it is written
        with a slash, so a plain word such as tests is not one."""
        return [path for path, slash in self.words(text)
                if path in self.files or slash and path in self.folders or self._pinned(path)]


class Checks:
    """The checks a fixed row may name: tests and test classes under tests/, and the parts the manifest uses, as the
    working copy holds them, and test files and instruction review records as HEAD holds them, since a record path may
    be left uncommitted beside a mark (fix round 1, row 1). Read once per mark."""

    def __init__(self, root):
        from . import parts as partlib
        self.root, self.holds = pathlib.Path(root), Held(root)
        self.tests, self.classes = set(), set()
        try:
            self.parts = partlib.used_names((self.root / "workspace.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self.parts = set()
        for path in sorted((self.root / "tests").glob("**/*.py")):
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            self.tests.update(re.findall(r"^\s*def (test_\w+)\s*\(", text, re.M))
            self.classes.update(re.findall(r"^\s*class (\w+)\s*[(:]", text, re.M))

    def _part(self, name, case):
        """A part the manifest uses and this working copy holds, as the rules check reads a `part#case` tag, and, when a
        case is named, a case its cases file holds by that name."""
        if name not in self.parts or not (self.root / "parts" / f"{name}.py").is_file():
            return False
        if not case:
            return True
        try:
            cases = json.loads((self.root / "parts" / f"{name}.cases.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return False
        return any(isinstance(c, dict) and c.get("name") == case for c in cases) if isinstance(cases, list) else False

    def named(self, text):
        """The checks the text names that exist here, or []."""
        raw = text.replace("*", "")
        bare = raw.replace("`", "")
        found = [n for n in TEST_NAME.findall(bare) if n in self.tests]
        found += [n for n in CLASS_NAME.findall(bare) if n in self.classes]
        found += [name for name, case in PART_NAME.findall(raw) if self._part(name, case)]
        found += [p for p in self.holds.named(bare) if p.startswith("tests/") and p.endswith(".py")
                  or p.startswith("docs/records/instruction-reviews/") and p.endswith(".md")]
        found += COMMAND.findall(raw)
        return found


def fixed_without_check(row, checks):
    """Why a row the author settled by a change names no check that fails without the fix, or None. Every disposition
    but open, declined, deferred and a duplicate claims a fix, a blank one too, as the re-check reads it
    (wslib/collect.py, `state`)."""
    from .defects import plain
    disposition = plain(row[7])
    if collects.SETTLED.match(disposition.lower()) or checks.named(row[7]):
        return None
    return (f"row {row[0]} is marked {disposition[:40]!r} and names no check that fails without the fix: name a test, "
            f"a test class, a part or a part's case, a test file, an instruction review record, or the command you "
            f"ran in backticks, such as fixed in abc1234: test_the_sum_of_two_negatives")


def declined_without_home(row, holds, found):
    """Why a declined row names no place where the defect now lives, or None. A home is a path HEAD holds, or a row of
    the defect register by its Where cell in quotes. A tracker key is one only for a security or architecture finding,
    with the quote or comment id its basis needs (Q133). holds: a `Held`. found: `defects.register`'s."""
    from . import defects
    disposition = defects.plain(row[7])
    if not disposition.lower().startswith("declined"):
        return None
    if holds.named(disposition) or defects.quoted(disposition, found["open"] | found["closed"]) or \
            (collects.dimension_of(row) in BASIS_DIMENSIONS and _ticket_shown(disposition)):
        return None
    absent = {holds.pin(path) for path, _ in holds.words(disposition) if holds.pin(path)}
    absent = sorted(pin for pin in absent if not (holds.root / pin / ".git").exists())
    return (f"row {row[0]} is declined and names no place where the defect now lives: name the committed file or "
            f"folder that holds it, or a committed defect register row by its Where cell in quotes, such as declined: "
            f"wslib/calc.py defines the sum this way, read at the tip"
            + (f". {absent[0]} is a pinned repository that is not checked out, so its files are not read: check it out, "
               f"or name {absent[0]} itself" if absent else ""))


def refusals(root, branch, reviewed, main=None):
    """(every reason `review mark` refuses, (completion, findings) paths when it would write)."""
    root = pathlib.Path(root)
    reasons = []
    dirty = _git(root, "status", "--porcelain=v1", "-z", "--untracked-files=all")
    entries, index, others = dirty.split("\0"), 0, []
    while index < len(entries):
        entry = entries[index]
        index += 1
        if len(entry) < 4:
            continue
        if entry[0] in "RC":
            index += 1
        if not left_out(entry[3:]):
            others.append(entry[3:])
    if others:
        reasons.append(f"the tree is not clean but for the record paths: {others[0]}"
                       + (f" and {len(others) - 1} more" if len(others) > 1 else "")
                       + " changed. Commit or remove them first")
    main = main_ref(root, main)
    remote = _rev(root, f"refs/remotes/origin/{branch}")
    if remote is None:
        reasons.append(f"origin holds no branch {branch}: commit and push the review's records, then mark")
    elif reviewed != remote:
        if not is_ancestor(root, reviewed, remote):
            reasons.append(f"the reviewed commit {reviewed[:12]} is not origin/{branch}'s tip {remote[:12]} nor an "
                           f"ancestor of it: push the branch, or review its tip")
        else:
            ok, why = walk(root, reviewed, remote, main)
            if not ok:
                reasons.append(f"origin/{branch} holds commits after the reviewed one that are not record-only: {why}. "
                               f"Review the new tip")
    completion_file = collects.completion_path(root, branch, reviewed)
    findings_file = collects.findings_path(root, branch, reviewed)
    try:
        completion = json.loads(completion_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        completion = None
    findings = collects.read_findings(findings_file) if findings_file.is_file() else None
    if findings is None or findings.get("tip") != reviewed:
        reasons.append(f"no findings record names the reviewed commit {reviewed[:12]}: run "
                       f"`python3 ws.py review collect` at it")
    if completion is None or completion.get("tip") != reviewed or completion.get("branch") != branch:
        reasons.append(f"no completion record of {branch} at {reviewed[:12]}: run `python3 ws.py review collect`")
        return reasons, None
    if completion.get("complete") is not True:
        reasons.append(f"the completion record is not complete: {', '.join(completion.get('not_complete') or ['?'])}")
    if not completion.get("whole_branch_pass"):
        reasons.append("the review has no whole-branch pass, so it gets no mark")
    if findings is None:
        return reasons, None
    rows = findings["rows"]
    written = completion.get("rows")
    if not isinstance(written, dict):
        reasons.append("the completion record holds no row fingerprints, as one collected before M4 slice L3: run "
                       "`python3 ws.py review collect` again")
    else:
        mine = {row[0]: row for row in rows}
        for number, value in sorted(written.items(), key=lambda item: int(item[0])):
            if number not in mine:
                reasons.append(f"row {number}, which the collector wrote, is missing from the findings record")
            elif collects.digest(mine[number]) != value:
                reasons.append(f"row {number} of the findings record differs from what the collector wrote, beyond "
                               f"its disposition")
        for number in mine:
            if number not in written:
                reasons.append(f"row {number} of the findings record was not written by the collector")
        for entry in completion.get("dimensions") or []:
            for number in entry.get("rows") or []:
                if str(number) not in mine:
                    reasons.append(f"row {number}, which {entry.get('label')} reported, is missing from the findings "
                                   f"record")
    chain = collects.carried(root, findings_file)
    settled = collects.rechecked_before(root, chain)
    reopens = collects.reopened_as(root, chain)
    every = {row[0]: row for row in rows}
    blocking = collects.open_blocking(rows, settled, reopens)
    for number in completion.get("open_blocking_rows") or []:     # the collector's list, read as well
        row = every.get(str(number))
        if row is None or collects.state(row, every, settled) == "open":
            blocking.append(number)
    reported = {int(n) for entry in completion.get("dimensions") or [] for n in entry.get("rows") or []}
    reported |= {int(item["new_row"]) for item in completion.get("rechecked") or [] if item.get("new_row")}
    rank = collects.grades(rows, reopens)
    for number in sorted(reported):        # first reported in the marked round (fix round 2, the coordinator's N8)
        row = every.get(str(number))
        if row is None or rank.get(str(number), 0) < collects.RANK["blocker"]:
            continue
        disposition = collects._disposition(row)
        if not disposition.startswith("declined"):
            reasons.append(f"row {number} is a blocking finding this round reported, {disposition or 'open'}: fix it and "
                           f"review the new tip, or {DECLINE}")
        elif declined_without_basis(row, every_dimension=True):
            reasons.append(declined_without_basis(row, every_dimension=True))
    for number in sorted(set(blocking)):
        reasons.append(f"row {number} is open at a blocking severity, counted at the stricter of a duplicate's two "
                       f"grades: fix it, or {DECLINE}")
    from . import defects
    checks, register = Checks(root), defects.register(root)
    for row in rows:
        if collects.state(row, every, settled) == "re-check":
            reasons.append(f"row {row[0]} is marked {row[7][:40]!r} and no re-check confirmed it: run a delta round")
        earlier_blocker = int(row[0]) not in reported and rank.get(row[0], 0) >= collects.RANK["blocker"]
        for why in (declined_without_basis(row), fixed_without_check(row, checks),
                    declined_without_home(row, checks.holds, register), defects.deferred_problem(row, register),
                    deferred_without_basis(row, register, earlier_blocker)):
            if why:
                reasons.append(why)
    span = set(_git(root, "rev-list", f"{completion.get('base')}..{reviewed}", check=False).stdout.split()) \
        if completion.get("base") else set()
    span.add(reviewed)
    collected = {}
    for record in dispatches.records(root, branch):
        if record.get("template") not in collects.REVIEWED or record.get("tip") not in span or \
                (record.get("repository") or ".") != ".":
            continue
        name = dispatches._path(root, record).relative_to(root).as_posix()
        if dispatches.running(record):
            reasons.append(f"the dispatch {name} is still running; collect once it ends")
            continue
        tip = record["tip"]
        if tip not in collected:
            try:
                other = json.loads(collects.completion_path(root, branch, tip).read_text(encoding="utf-8"))
                collected[tip] = {seen["record"] for e in other.get("dimensions") or [] for seen in e.get("attempts") or []}
            except (OSError, ValueError):
                collected[tip] = set()
        if name not in collected[tip]:
            reasons.append(f"the dispatch {name} was not collected: run `python3 ws.py review collect --tip "
                           f"{tip[:12]}`, so no session's findings are left out")
    return reasons, (completion_file, findings_file)


def write(root, tip=None, branch=None, main=None, now=None, out=print):
    """Write the mark for the reviewed commit, or raise MarkError with every reason it does not hold."""
    root = pathlib.Path(root).resolve()
    branch = branch or dispatches.branch_of(root)
    head = _rev(root, "HEAD")
    reviewed = _rev(root, tip) if tip else _reviewed(root, branch, head)
    if reviewed is None:
        raise MarkError(f"no commit on {branch}'s first-parent line, reached over record-only commits from HEAD, has a "
                        f"completion record: run `python3 ws.py review collect`, or give --tip")
    reasons, files = refusals(root, branch, reviewed, main)
    if reasons:
        raise MarkError("no mark is written, because:\n  " + "\n  ".join(reasons))
    completion_file, findings_file = files
    base = json.loads(completion_file.read_text(encoding="utf-8"))["base"]
    mark = {"version": 1, "branch": branch, "tip": reviewed, "base": base,
            "fingerprint": fingerprint(root, base, reviewed),
            "completion_record": completion_file.relative_to(root).as_posix(),
            "completion_sha256": text_hash(completion_file.read_text(encoding="utf-8")),
            "findings_record": findings_file.relative_to(root).as_posix(),
            "findings_sha256": text_hash(findings_file.read_text(encoding="utf-8")),
            "marked": (datetime.datetime.fromtimestamp(now, datetime.timezone.utc) if now else
                       datetime.datetime.now(datetime.timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "accepted": None, "basis": BASIS}
    path = root / mark_path(branch, reviewed)
    collects._write(root, path, json.dumps(mark, indent=1) + "\n")
    out(f"Marked {reviewed[:12]} on {branch}: {path.relative_to(root).as_posix()}. Commit it, staged by name, and "
        f"push; the commits after the reviewed one change only record paths, so the mark stands at the new tip.")
    return mark


def accept(root, branch=None, now=None, out=print, stdin=None, environ=None):
    """A person's acceptance of a `rebased` mark at the tip: a mark at HEAD that names the mark it was accepted from.
    Only a person at a terminal accepts one: it refuses in an agent's session, as `review cap` does, beside the
    `person_only` hook that refuses an agent's command line (M4 slice L4). stdin and environ: the caller's, by
    default."""
    from .review import not_a_person
    refused = not_a_person(sys.stdin if stdin is None else stdin, os.environ if environ is None else environ,
                           "accepts a rebased mark")
    if refused:
        raise MarkError(refused)
    root = pathlib.Path(root).resolve()
    branch = branch or dispatches.branch_of(root)
    found = status(root, "HEAD")
    if found["answer"] != "rebased":
        raise MarkError(f"the tip reads {found['answer']}, not rebased: only a rebased mark is accepted")
    tip = _rev(root, "HEAD")
    earlier = found["mark"]
    base = merge_base(root, main_ref(root), tip)
    mark = dict(earlier, branch=branch, tip=tip, base=base,
                marked=(datetime.datetime.fromtimestamp(now, datetime.timezone.utc) if now else
                        datetime.datetime.now(datetime.timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                accepted={"from": found["path"], "by": "a person at a terminal",
                          "date": datetime.date.today().isoformat()})
    path = root / mark_path(branch, tip)
    collects._write(root, path, json.dumps(mark, indent=1) + "\n")
    out(f"Accepted the mark {found['path']} for {tip[:12]}: {path.relative_to(root).as_posix()}. Commit and push it.")
    return mark


# ---------------------------------------------------------------- the gate for a pull request

def teach_back(repo, head, base):
    """(answer, why) of the teach-back mark at head, for the change from base: `passed` lets `ws.py ready` publish in
    a `person` repository. A person's `ws.py teach-back` writes the mark (wslib/teachback.py). base stands for main, as
    it does for the review mark, so a local main that holds more than the pull request's base hides no commit."""
    from . import teachback
    return teachback.read(repo, head, main=base)


def gate(repo, base, head, publishing=False, ready=False, teach_back=None):
    """(0 or 1, lines): whether the pull request from base to head may pass. Every record is read from head's tree,
    and the machinery list from base's manifest. publishing: an agent's publish or merge, which a range that changes
    .github/workflows/ never passes, since CI runs the pull request's own workflow. ready: the publish of a draft, as
    `ws.py ready` asks it, which in a repository whose merge policy in base's manifest is `person` also needs a
    passed teach-back mark at head, whatever the range changes (M4 slice L6, wslib/policy.py). teach_back: the
    reader of that mark; a test's stand-in."""
    repo = pathlib.Path(repo)
    base_sha, head_sha = _rev(repo, base), _rev(repo, head)
    if base_sha is None or head_sha is None:
        return 1, [f"this clone does not hold {base if base_sha is None else head}: fetch it first"]
    text = _git(repo, "cat-file", "blob", f"{base_sha}:workspace.json", check=False)
    try:
        manifest = json.loads(text.stdout) if text.returncode == 0 else None
    except ValueError:
        manifest = None
    if manifest is None:
        return 1, [f"the base {base_sha[:12]} holds no manifest this engine reads, so the machinery list is unknown"]
    mb = merge_base(repo, base_sha, head_sha)
    if mb is None:
        return 1, [f"{head_sha[:12]} shares no history with {base_sha[:12]}"]
    paths = changed(repo, mb, head_sha)
    lines = []
    workflows = [p for p in paths if p.startswith(WORKFLOWS)]
    if publishing and workflows:
        return 1, [f"the range changes {workflows[0]}, and CI runs the pull request's own workflow, so no agent "
                   f"publishes or merges it: a person does, after its own review"]
    held = _teach_back(repo, base_sha, head_sha, manifest, teach_back) if ready else None
    need = needing(paths, machinery_of(manifest))
    if not need:
        if held:
            return 1, [held]
        return 0, ["the range changes no machinery path and no code under src/, so it needs no mark: the instruction "
                   "review's trailers hold its pages"]
    found = status(repo, head_sha, Source(repo, head_sha), base_sha)
    for path, why in found["forged"]:
        lines.append(f"{path} does not stand: {why}")
    if found["answer"] != "reviewed":
        lines.append(f"the range changes {need[0]}" + (f" and {len(need) - 1} more" if len(need) > 1 else "")
                     + f", and its head {head_sha[:12]} reads {found['answer']}: {found['why']}. Review it through "
                       f"the review orchestrator (docs/playbooks/review-orchestrator.md), then mark it with "
                       f"`python3 ws.py review mark`")
        return 1, lines + ([held] if held else [])
    mine = fingerprint(repo, mb, head_sha)
    if mine != found["mark"]["fingerprint"]:
        lines.append(f"the head {head_sha[:12]} reads reviewed from {found['path']}, but the branch's patch at the "
                     f"head does not match the mark's fingerprint: something beyond the record paths changed, or "
                     f"the branch was stacked on another that has since merged, so its patch is now taken from a newer "
                     f"base. Merge main into the branch, then run a full review round on its tip")
        return 1, lines + ([held] if held else [])
    lines.append(f"the head {head_sha[:12]} reads reviewed: {found['why']} ({found['path']})")
    if held:
        return 1, lines + [held]
    return 0, lines


def _teach_back(repo, base, head, manifest, reader=None):
    """Why a publish waits for a teach-back, or None: in a `person` repository, by the merge policy of the base's
    manifest, which the gate has read, and its outward-write list, the head needs a passed teach-back mark (M4 slice
    L6)."""
    from . import merge as merges
    from . import policy
    who, why = merges.merge_policy(repo, base, manifest=manifest)
    if who != policy.PERSON:
        return None
    answer, said = (reader or teach_back)(repo, head, base)
    if answer == "passed":
        return None
    return (f"this repository's merge policy is person ({why}), so a pull request is published only with a passed "
            f"teach-back mark at its head commit {head[:12]}, and it reads {answer}: {said}")


def _safe_members(archive, folder):
    for member in archive.getmembers():
        name = member.name
        if name.startswith(("/", "\\")) or ".." in pathlib.PurePosixPath(name).parts or \
                not (member.isfile() or member.isdir()):
            raise MarkError(f"the base's engine holds {name}, which cannot be unpacked safely")
        yield member


def run_from_base(root, base, argv, timeout=600):
    """(exit code, output) of `ws.py ARGV`, run with ws.py and wslib/ as the base commit holds them, against this
    repository. The engine that judges a change is the one the change would replace."""
    import io
    import tarfile
    data = subprocess.run(["git", "-C", str(root), "archive", "--format=tar", base, "ws.py", "wslib"],
                          capture_output=True, stdin=subprocess.DEVNULL)
    if data.returncode != 0:
        return 2, f"git cannot read the engine at the base {base[:12]}: {data.stderr.decode('utf-8', 'replace').strip()}"
    place = pathlib.Path(tempfile.mkdtemp(prefix="ws-base-engine-"))
    try:
        with tarfile.open(fileobj=io.BytesIO(data.stdout)) as archive:
            archive.extractall(place, members=list(_safe_members(archive, place)))
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        try:
            done = subprocess.run([sys.executable, str(place / "ws.py"), "--root", str(root), *argv],
                                  capture_output=True, text=True, encoding="utf-8", errors="replace", env=env,
                                  timeout=timeout, stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            return 2, f"the base's engine did not answer within {timeout} seconds"
        return done.returncode, (done.stdout + done.stderr).strip()
    finally:
        shutil.rmtree(place, ignore_errors=True)


# ---------------------------------------------------------------- the hook's fact

def pull_request_facts(root, command, cwd, environ=None, targets=None):
    """{prcalls.key(call): fact} for each call in the command that opens a pull request, for `review_gate`:
    {"repository": "this" or "other", "head", "pushed", "needs": [paths], "answer", "why"}, or {"unresolved": why}.
    Only a pull request in this repository's origin is judged; its tip is the branch's remote-tracking ref."""
    from . import gitrules, prcalls, shell, shellfacts
    from . import parts as partlib
    environ = os.environ if environ is None else environ
    facts = {}
    for call in shell.analyze(command):
        found = prcalls.pull_request(call.get("gh")) if call.get("gh") else None
        if not found or found["kind"] != "create":
            continue
        try:
            target = (targets or {}).get(gitrules.target_key(call)) or shellfacts._gh_target(call, cwd, environ)
            facts[prcalls.key(call)] = _pull_request_fact(root, call, found, cwd, target, gitrules, shellfacts,
                                                          partlib)
        except (DispatchError, OSError, ValueError) as error:
            facts[prcalls.key(call)] = {"unresolved": f"git could not answer: {error}"}
    return facts


def _head_file(folder):
    """The branch the working copy's HEAD file names, read with no git call, or None: a guess the refs then check."""
    here = pathlib.Path(folder)
    for place in [here, *here.parents]:
        dot = place / ".git"
        try:
            if dot.is_dir():
                text = (dot / "HEAD").read_text(encoding="utf-8")
            elif dot.is_file():
                gitdir = dot.read_text(encoding="utf-8").strip().partition("gitdir:")[2].strip()
                text = ((place / gitdir) / "HEAD").read_text(encoding="utf-8")
            else:
                continue
        except OSError:
            return None
        text = text.strip()
        return text[len("ref: refs/heads/"):] if text.startswith("ref: refs/heads/") else None
    return None


def _refs(folder):
    """({ref: commit}, the branch checked out or None), in one for-each-ref; an unborn branch from symbolic-ref."""
    listed = _git(folder, "for-each-ref", "--format=%(HEAD)%09%(refname)%09%(objectname)", "refs/heads",
                  "refs/remotes/origin", check=False).stdout
    refs, current = {}, None
    for line in listed.splitlines():
        mark, name, sha = (line.split("\t") + ["", "", ""])[:3]
        if name and sha:
            refs[name] = sha
            if mark == "*" and name.startswith("refs/heads/"):
                current = name[len("refs/heads/"):]
    if current is None:           # an unborn branch has no ref row to mark: ask git which branch is checked out
        done = _git(folder, "symbolic-ref", "-q", "--short", "HEAD", check=False)
        current = done.stdout.strip() if done.returncode == 0 and done.stdout.strip() else None
    return refs, current


def _side_by_side(folder, head=None, pushed=None, main=None, reads_refs=True):
    """The refs, and, given the pushed tip and main, the range's paths, the history and the marks, each read in a
    thread of its own (perf round 2)."""
    import threading
    found, threads = {}, []

    failed = []

    def run(name, function, *args):
        def work():
            try:
                found[name] = function(*args)
            except Exception as error:        # raised again below, so the caller reads it as unresolved
                failed.append(error)
        threads.append(threading.Thread(target=work))

    if reads_refs:
        run("refs", _refs, folder)
    if pushed and main:
        found["source"] = Source(folder, pushed)          # a ref name or a commit: cat-file reads either
        run("diff", lambda: _git(folder, "diff", "--name-only", "--no-renames", "--ignore-submodules=none", "-z",
                                 f"{main}...{pushed}", check=False))
        run("history", _history, folder, pushed, main)
        run("marks", _marks_warmed, found["source"], folder, _slug(head or ""))
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    if failed:
        raise failed[0]
    return found


def _marks_warmed(source, folder, own):
    """`marks`, then each fingerprint the branch's own marks will be checked against, while the range and the
    history are still being read beside it (perf round 2)."""
    found = marks(source)
    for path, mark in found:
        if isinstance(mark, dict) and path.startswith(f"{MARKS}/{own}/") and SHA.fullmatch(str(mark.get("base"))) \
                and SHA.fullmatch(str(mark.get("tip"))):
            try:
                fingerprint(folder, mark["base"], mark["tip"])
            except DispatchError:
                pass
    return found


def _same(one, other):
    return all(str(one.get(k) or "").lower() == str(other.get(k) or "").lower() for k in ("host", "owner", "name"))


def _pull_request_fact(root, call, found, cwd, target, gitrules, shellfacts, partlib):
    if target.get("unresolved"):
        return {"unresolved": f"the repository it opens in is unknown ({target['unresolved']})"}
    remotes = shellfacts._remotes(["-C", str(root)])     # read once per hook call, with gh's target
    if remotes is None:
        return {"unresolved": "git did not say what this repository's remotes are"}
    url = (remotes.get("origin") or {}).get("url") or ""
    origin = gitrules.parse_url(url.strip()) if url.strip() else {}
    if not origin.get("owner") or not any(_same(d, origin) for d in target.get("destinations") or ()):
        return {"repository": "other"}
    folder = shellfacts._place(cwd, call.get("cwd"))
    if folder is None or not folder.is_dir():
        return {"unresolved": "the folder gh runs in cannot be placed"}
    # The refs, the range's paths, the commits after main and the marks are read side by side, four git processes at
    # once, named by ref from the branch the working copy's HEAD file names (perf round 2); when that guess does not
    # hold, they are read again from the refs' commits, one after another.
    base = found["base"] or "main"
    guess = found["head"] or _head_file(folder)
    guessed = bool(guess) and ":" not in guess
    jobs = _side_by_side(folder, guess, f"refs/remotes/origin/{guess}", f"refs/remotes/origin/{base}") if guessed \
        else _side_by_side(folder)
    refs, current = jobs["refs"]
    head = found["head"] or current
    if not head or ":" in head:
        return {"unresolved": "the branch it opens from is not one of this repository's branches by name"}
    if head == base:
        return {"repository": "this", "head": head, "needs": []}
    wanted = (f"refs/remotes/origin/{head}", f"refs/remotes/origin/{base}", f"refs/heads/{base}")
    pushed = refs.get(wanted[0])
    if pushed is None:
        return {"unresolved": f"origin holds no branch {head}, so the tip it would open at is unknown: push it first"}
    main = refs.get(wanted[1]) or refs.get(wanted[2])
    if main is None:
        return {"unresolved": f"neither origin/{base} nor {base} is here, so the range cannot be read"}
    order = (jobs.get("history") or {}).get("order") or []
    # The guessed wave read by ref name; a fetch that moved the ref between it and for-each-ref mixes two states, so
    # unless the wave's newest commit is the pushed one, it is read again by commit (perf round 3).
    results = jobs if guessed and head == guess and refs.get(wanted[1]) and order[:1] == [pushed] else \
        _side_by_side(folder, head, pushed, main, reads_refs=False)
    source, done, history, found_marks = results["source"], results["diff"], results["history"], results["marks"]
    if done.returncode != 0:
        return {"unresolved": f"the branch {head} shares no history with {base} here"}
    paths = [p for p in done.stdout.split("\0") if p]
    need = needing(paths, machinery_of(partlib.load_manifest(root, hook=True)))
    if not need:
        return {"repository": "this", "head": head, "pushed": pushed, "needs": []}
    found = status(folder, pushed, source, main, history=history, found=found_marks)
    return {"repository": "this", "head": head, "pushed": pushed, "needs": need[:3], "answer": found["answer"],
            "why": found["why"]}
