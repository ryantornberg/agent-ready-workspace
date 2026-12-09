"""Dispatch: start one fresh agent session from a template file, wait for it, and record it.

`python3 ws.py dispatch TEMPLATE --tier TIER --input NAME=VALUE ...` fills the template file
wslib/templates/TEMPLATE.txt and starts one headless session on the tier's model and effort, as the manifest's
"tiers" binds them. The prompt is the template's text with its placeholders filled, and nothing else, so a
critic never gets the author's reasoning. Each placeholder has a type, and a value that does not match it is
refused. The session starts clean: in a worktree of its own at the tip, with project settings only, and with
WS_DISPATCH set, so the session-start runner runs no session-start hook. A reviewer's edit tools are off. A
template that writes, such as the red team's, gets write tools; when the session ends, the dispatch refuses any
change but the paths it may write, and copies those back. At its time limit, 30 minutes, the dispatch kills the
session's process group, since a killed agent tool's children can outlive it.

Every session is recorded in docs/records/reviews/dispatches/<branch>/, one JSON file each, which the edit ledger
holds so the author can stage it. A record holds the template, tier, model, effort, tool, inputs, prompt and its
hash, the repository and the worktree the session ran in, the session id, its end and a hash of its transcript
then, the reply, the outcome, the duration and the token use the tool reports. `ws.py review collect`
(wslib/collect.py) binds a transcript to its record by those. One label (a
dimension, or the template's name) gets one session at a tip, and one retry when its first reply had no closed
report. A template marked "cap: yes" counts against the branch's cap of review sessions.

The API L2 and L5 call, kept small:
    load_template(root, name) -> Template          .fill(values) -> prompt; .matches(prompt) -> values or None
    dispatch(root, name, tier, inputs, ...) -> the record
    records(root, branch); used(root, branch); cap(root, branch); branch_of(root)
    ADAPTERS["claude-code"], ADAPTERS["codex"]      .command(), .read(events), .transcript(session_id),
                                                    .session(transcript rows)
"""
import datetime
import hashlib
import json
import os
import pathlib
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time

from . import lease as leases
from . import ledger as ledgers
from . import markdown
from . import parts as partlib
from .dispatch_template import (AUTOMATIC, PLACEHOLDER, TIERS, TYPES, DispatchError, Input,  # noqa: F401
                                Template)

TEMPLATES = "wslib/templates"
RECORDS = "docs/records/reviews/dispatches"
WORKTREES = ".claude/worktrees"
LIMIT = 30 * 60          # seconds a session may run; decision 0020 chose 30 minutes
GRACE = 10               # seconds a session may stay after its last event before its group is killed
DEFAULT_CAP = 16         # review sessions per pull request, until the review_gate part's entry sets "cap"
DIFF = ".dispatch/change.diff"                    # where a template's reader finds the change, in its folder
ENVIRONMENT = "WS_DISPATCH"                       # set in every dispatched session; the session-start runner reads it
CLOSED = "closed"
LOCK = threading.RLock()   # a round dispatches at once: the checks before a start, each write and git take turns
START_LOCK = "ws-dispatch.lock"   # in the working copy's git folder: two dispatch processes take turns at the start
START_WAIT = 30.0                 # seconds a dispatch waits for another's start checks before it refuses
STALE = 10 * 60      # seconds past its time limit after which a running record is dead, whatever its process id says

def template_names(root):
    folder = pathlib.Path(root) / TEMPLATES
    return sorted(p.stem for p in folder.glob("*.txt")) if folder.is_dir() else []


def load_template(root, name):
    if not re.fullmatch(r"[a-z][a-z0-9-]*", name or ""):
        raise DispatchError(f'"{name}" is not a template name; the templates are {", ".join(template_names(root))}')
    path = pathlib.Path(root) / TEMPLATES / f"{name}.txt"
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        raise DispatchError(f'no template "{name}"; the templates are {", ".join(template_names(root))}')
    return Template(name, text)


# ---------------------------------------------------------------- typed inputs

def _git(folder, *args, check=True):
    done = subprocess.run(["git", "-C", str(folder), "-c", "core.quotePath=false", *args], capture_output=True,
                          text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    if check and done.returncode != 0:
        raise DispatchError(f"git {' '.join(args)} failed: {done.stderr.strip() or done.stdout.strip()}")
    return done.stdout if check else done


def _relative(value, name):
    path = value.strip().replace("\\", "/")
    parts = path.split("/")
    if not path or path.startswith("/") or re.match(r"^[A-Za-z]:", path) or ".." in parts or "" in parts[:-1]:
        raise DispatchError(f'<{name}>: "{value}" is not a path inside the workspace, relative to its top')
    return path.rstrip("/")


def _record_path(value, name):
    path = _relative(value, name)
    if not path.startswith("docs/records/") or not path.endswith(".md"):
        raise DispatchError(f'<{name}>: "{value}" is not a record path, a .md file under docs/records/')
    return path


def _rows(root, value, name):
    """The rows numbered in `value`, PATH#HEADING:N,N, read from the table under that heading only: a plan holds
    several numbered tables, so a number alone could pick a row of the wrong one."""
    path, cut, rest = value.partition("#")
    heading, cut2, numbers = rest.rpartition(":")
    if not cut or not cut2 or not heading:
        raise DispatchError(f'<{name}>: "{value}" is not a record\'s rows: give the file, the anchor of the heading '
                            f'the table sits under and the row numbers, such as docs/plans/p.md#review-of-abc1234:3,5')
    path = _relative(path, name)
    try:
        text = (pathlib.Path(root) / path).read_text(encoding="utf-8")
    except OSError:
        raise DispatchError(f"<{name}>: cannot read {path}")
    section, level, seen = None, 0, {}
    for line in text.splitlines():
        found = re.match(r"^(#{1,6})\s+(.*)$", line)
        if found:
            base = markdown.slug(found.group(2))
            count = seen.get(base, 0)
            seen[base] = count + 1
            anchor = base if count == 0 else f"{base}-{count}"
            if section is not None and len(found.group(1)) <= level:
                break
            if anchor == heading:
                section, level = [], len(found.group(1))
            continue
        if section is not None:
            section.append(line)
    if section is None:
        raise DispatchError(f"<{name}>: {path} has no heading with the anchor #{heading}")
    rows = []
    for number in numbers.split(","):
        number = number.strip()
        if not number.isdigit():
            raise DispatchError(f'<{name}>: "{number}" is not a row number')
        lines = [line for line in section if re.match(rf"^\|\s*{number}\s*\|", line)]
        if len(lines) != 1:
            raise DispatchError(f"<{name}>: the section #{heading} of {path} has "
                                f"{'no' if not lines else len(lines)} table rows numbered {number}; it needs one")
        rows.append(lines[0].strip())
    return "\n".join(rows)


def resolve(root, template, raw, repository=None):
    """Each input's value, checked against its type. raw maps a name to the text given. Refuses a missing,
    unknown or ill-typed input."""
    repository = repository or root
    for name in raw:
        if name not in template.inputs:
            raise DispatchError(f'the template {template.name} has no input "{name}"; it takes '
                                f'{", ".join(template.inputs) or "none"}')
    values = {}
    for name, spec in template.inputs.items():
        if name not in raw:
            raise DispatchError(f"no value given for <{name}>, a {spec.spec}: give --input \"{name}=VALUE\"")
        value = raw[name]
        if spec.literal is not None and value.strip() == spec.literal:
            values[name] = spec.literal
            continue
        kind = spec.kind
        if kind == "choice":
            if value not in spec.choices:
                raise DispatchError(f'<{name}>: "{value}" is not one of: {" | ".join(spec.choices)}')
            values[name] = value
        elif kind == "commit":
            done = _git(repository, "rev-parse", "--verify", "-q", f"{value}^{{commit}}", check=False)
            if done.returncode != 0 or not value.strip():
                raise DispatchError(f'<{name}>: "{value}" is not a commit in {pathlib.Path(repository).name}')
            values[name] = done.stdout.strip()
        elif kind in ("path", "paths"):
            paths = [_relative(v, name) for v in value.split(",")] if kind == "paths" else [_relative(value, name)]
            for path in paths:
                if not (pathlib.Path(root) / path).exists():
                    raise DispatchError(f"<{name}>: {path} does not exist")
            values[name] = ", ".join(paths)
        elif kind in ("record path", "record paths"):
            paths = [_record_path(v, name) for v in value.split(",")] if kind == "record paths" \
                else [_record_path(value, name)]
            values[name] = ", ".join(paths)
        elif kind == "date":
            try:
                datetime.date.fromisoformat(value.strip())
            except ValueError:
                raise DispatchError(f'<{name}>: "{value}" is not a date, YYYY-MM-DD')
            values[name] = value.strip()
        elif kind == "rows":
            values[name] = _rows(root, value, name)
        elif kind == "text file":
            try:
                text = pathlib.Path(value).expanduser().read_text(encoding="utf-8").strip("\n")
            except (OSError, UnicodeDecodeError):
                raise DispatchError(f"<{name}>: cannot read the file {value}; this input is text read from a file")
            if not text.strip():
                raise DispatchError(f"<{name}>: the file {value} is empty")
            values[name] = text
    return values


def split_paths(value):
    return [] if not value or value == "none" else [p.strip() for p in value.split(",") if p.strip()]


# ---------------------------------------------------------------- agent tools

def _events(lines):
    found = []
    for line in lines:
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict):
            found.append(event)
    return found


class ClaudeCode:
    """Claude Code, headless: `claude -p`, the prompt on standard input, stream-json output. Project settings only,
    no MCP server, and only the tools named, so a reviewer has Read, Grep and Glob and no Bash: an allow list with
    a command prefix does not stop a write such as `git diff --output` (L0's finding)."""
    name = "claude-code"
    READ = ("Read", "Grep", "Glob")
    WRITE = ("Write", "Edit")
    DENY = ("Bash", "NotebookEdit", "WebFetch", "WebSearch", "Agent", "Task",
            "Read(~/.claude/projects/**)", "Read(~/.codex/**)")      # no session reads another's transcript

    def program(self):
        return shutil.which("claude") or "claude"

    def settings(self, writes):
        tools = self.READ + (self.WRITE if writes else ())
        return {"permissions": {"allow": list(tools),
                                "deny": list(self.DENY + (() if writes else self.WRITE))}}

    def command(self, model, effort, writes, settings_file):
        tools = self.READ + (self.WRITE if writes else ())
        return [self.program(), "-p", "--model", model, "--effort", effort, "--setting-sources", "project",
                "--strict-mcp-config", "--output-format", "stream-json", "--verbose", "--permission-mode", "dontAsk",
                "--settings", str(settings_file), "--tools", ",".join(tools)]

    def ended(self, events):
        return any(e.get("type") == "result" for e in events)

    def read(self, events):
        """{session, model, reply, ended, usage}: the reply is the result event's text; a session killed before
        its result event has none."""
        found = {"session": None, "model": None, "reply": None, "ended": False, "usage": None}
        for event in events:
            if event.get("session_id"):
                found["session"] = found["session"] or event["session_id"]
            if event.get("type") == "system" and event.get("subtype") == "init":
                found["model"] = event.get("model")
            if event.get("type") == "result":
                found["ended"] = True
                if not event.get("is_error") and isinstance(event.get("result"), str):
                    found["reply"] = event["result"]
                usage = dict(event.get("usage") or {})
                if "total_cost_usd" in event:
                    usage["total_cost_usd"] = event["total_cost_usd"]
                found["usage"] = usage or None
        return found

    def transcript(self, session, home=None):
        base = pathlib.Path(home or pathlib.Path.home()) / ".claude" / "projects"
        return next(iter(sorted(base.glob(f"*/{session}.jsonl"))), None) if session else None

    HARNESS = ("isMeta", "isCompactSummary")   # a user row the tool itself adds, not a person's turn

    def session(self, rows):
        """What a session's transcript file holds: {sessions, cwd, prompts, reply, ended}. A person's turn, a prompt,
        is a user row whose content is text and not tool results, unless the tool marks it as its own (L0); a resumed
        session adds a second one. The reply is the text of the last assistant message, and the session ended
        cleanly when a cost-state row follows its last message (L0)."""
        found = {"sessions": set(), "cwd": None, "prompts": [], "reply": None, "ended": False}
        message, texts = None, []
        for row in rows:
            if row.get("sessionId"):
                found["sessions"].add(row["sessionId"])
            kind = row.get("type")
            if kind == "user":
                content = (row.get("message") or {}).get("content")
                blocks = content if isinstance(content, list) else []
                if any(row.get(mark) for mark in self.HARNESS):
                    continue
                if blocks and all(isinstance(b, dict) and b.get("type") == "tool_result" for b in blocks):
                    found["ended"] = False
                    continue
                text = content if isinstance(content, str) else "\n".join(
                    b.get("text", "") for b in blocks if isinstance(b, dict) and b.get("type") == "text")
                found["prompts"].append({"text": text, "at": row.get("timestamp")})
                found["cwd"] = found["cwd"] or row.get("cwd")
                found.update(reply=None, ended=False)
                message, texts = None, []
            elif kind == "assistant":
                body = row.get("message") or {}
                if body.get("id") != message:
                    message, texts = body.get("id"), []
                texts += [b["text"] for b in body.get("content") or []
                          if isinstance(b, dict) and b.get("type") == "text" and isinstance(b.get("text"), str)]
                found.update(reply="\n\n".join(texts) if texts else None, ended=False)
            elif kind == "cost-state":
                found["ended"] = True
        return found


class Codex:
    """Codex CLI, headless: `codex exec`, the prompt on standard input. It passes -s read-only every time and never
    resumes, since a resumed session ran with the person's own sandbox (L0's finding); so it runs no template that
    writes. Its reply is the last agent
    message; turn.completed marks a clean end and carries the token use."""
    name = "codex"

    def program(self):
        return shutil.which("codex") or "codex"

    def settings(self, writes):
        return None

    def command(self, model, effort, writes, settings_file=None):
        if writes:
            raise DispatchError("a Codex session runs read-only every time, so it starts no template that writes")
        return [self.program(), "exec", "-m", model, "-c", f"model_reasoning_effort={effort}",
                "-s", "read-only", "--json", "-"]

    def ended(self, events):
        return any(e.get("type") == "turn.completed" for e in events)

    def read(self, events):
        found = {"session": None, "model": None, "reply": None, "ended": False, "usage": None}
        for event in events:
            if event.get("type") == "thread.started":
                found["session"] = event.get("thread_id")
            item = event.get("item") if isinstance(event.get("item"), dict) else {}
            if event.get("type") == "item.completed" and item.get("type") == "agent_message":
                found["reply"] = item.get("text")
            if event.get("type") == "turn.completed":
                found["ended"] = True
                found["usage"] = event.get("usage")
        if not found["ended"]:
            found["reply"] = None
        return found

    def transcript(self, session, home=None):
        base = pathlib.Path(home or pathlib.Path.home()) / ".codex" / "sessions"
        return next(iter(sorted(base.glob(f"*/*/*/rollout-*-{session}.jsonl"))), None) if session else None

    def session(self, rows):
        """What a rollout file holds, as ClaudeCode.session reads a transcript. A person's turn is an item_completed
        event whose item is a UserMessage; the tool's own environment text is a user message with no such item (L0),
        and a resumed session adds a second one. The reply is the last AgentMessage, and the session ended cleanly
        when a task_complete event follows its last turn."""
        found = {"sessions": set(), "cwd": None, "prompts": [], "reply": None, "ended": False}
        for row in rows:
            payload = row.get("payload") if isinstance(row.get("payload"), dict) else {}
            kind = row.get("type")
            if kind == "session_meta":
                found["sessions"].add(payload.get("id"))
                found["cwd"] = found["cwd"] or payload.get("cwd")
            if kind != "event_msg":
                continue
            if payload.get("thread_id"):
                found["sessions"].add(payload["thread_id"])
            event = payload.get("type")
            if event == "task_started":
                found["ended"] = False
            elif event == "task_complete":
                found["ended"] = True
            elif event == "item_completed":
                item = payload.get("item") if isinstance(payload.get("item"), dict) else {}
                text = "\n".join(c.get("text", "") for c in item.get("content") or []
                                 if isinstance(c, dict) and isinstance(c.get("text"), str))
                if item.get("type") == "UserMessage":
                    found["prompts"].append({"text": text, "at": row.get("timestamp")})
                    found.update(reply=None, ended=False)
                elif item.get("type") == "AgentMessage":
                    found["reply"] = text
        found["sessions"].discard(None)
        return found


ADAPTERS = {"claude-code": ClaudeCode(), "codex": Codex()}
# The tools a dispatch may start. The manifest's tier binding names Claude Code models, and Codex CLI has no
# binding of its own, so a Codex dispatch could not run at the tier's model: its adapter reads recorded output
# only, and the README marks the review gate "one tool".
DISPATCHES = ("claude-code",)


# ---------------------------------------------------------------- running a session

def kill_group(process):
    """Kill the session and every process it started: an agent tool's child can outlive the tool (L0)."""
    if os.name == "posix":
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
    else:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(process.pid)], capture_output=True)
    try:
        process.kill()
    except OSError:
        pass


def run_session(argv, prompt, cwd, env, limit, ended, grace=GRACE):
    """Start argv in its own process group with the prompt on standard input; stop at the limit, or `grace`
    seconds after the output shows its end. Returns (output lines, timed out, seconds)."""
    group = {"start_new_session": True} if os.name == "posix" else \
        {"creationflags": getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)}
    started = time.monotonic()
    process = subprocess.Popen(argv, cwd=str(cwd), env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL, text=True, encoding="utf-8", errors="replace", **group)
    lines = []

    def pump():
        for line in process.stdout:
            lines.append(line)
    reader = threading.Thread(target=pump, daemon=True)
    reader.start()
    timed_out, seen_end = False, None
    try:
        try:
            process.stdin.write(prompt)
            process.stdin.close()
        except OSError:
            pass
        while process.poll() is None:
            now = time.monotonic()
            if now - started > limit:
                timed_out = True
                break
            if seen_end is None and ended(_events(list(lines))):
                seen_end = now
            if seen_end is not None and now - seen_end > grace:
                break
            time.sleep(0.2)
    finally:
        kill_group(process)      # an interrupt at the terminal, too, leaves no session running (M4 slice L5)
    reader.join(5)
    try:
        process.wait(5)
        process.stdout.close()
    except (OSError, subprocess.TimeoutExpired):
        pass
    return list(lines), timed_out, round(time.monotonic() - started, 1)


# ---------------------------------------------------------------- records

def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "x"


def branch_of(root):
    done = _git(root, "symbolic-ref", "-q", "--short", "HEAD", check=False)
    branch = done.stdout.strip()
    if done.returncode != 0 or not branch:
        raise DispatchError("the working copy is on no branch; a dispatch is counted per branch, so check one out")
    return branch


def folder(root, branch):
    return pathlib.Path(root) / RECORDS / slug(branch)


def records(root, branch):
    """Every dispatch record of the branch, oldest first."""
    found = []
    place = folder(root, branch)
    for path in sorted(place.glob("*.json")) if place.is_dir() else []:
        if path.name == "cap.json" or path.name.endswith(".part"):
            continue
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            raise DispatchError(f"cannot read the dispatch record {path.relative_to(root).as_posix()}")
        found.append(record)
    return sorted(found, key=lambda r: (r.get("started") or "", r.get("label") or ""))


def all_records(root):
    """Every dispatch record, in every branch's folder, oldest first."""
    base = pathlib.Path(root) / RECORDS
    found = []
    for place in sorted(p for p in base.iterdir() if p.is_dir()) if base.is_dir() else []:
        found += records(root, place.name)
    return sorted(found, key=lambda r: (r.get("started") or "", r.get("label") or ""))


def range_tips(repository, tip):
    """The commits of the pull request whose tip this is: those after its merge base with origin/main, or main,
    and the tip itself. A record at any of them counts against the pull request, whatever folder holds it."""
    for target in ("origin/main", "main"):
        done = _git(repository, "merge-base", target, tip, check=False)
        if done.returncode == 0 and done.stdout.strip():
            listed = _git(repository, "rev-list", f"{done.stdout.strip()}..{tip}", check=False)
            if listed.returncode == 0:
                return set(listed.stdout.split()) | {tip}
    return {tip}


def used(root, branch, tip=None, repository=None):
    """The review sessions the pull request has used against its cap: every counted record in the branch's folder,
    and every counted record in any folder at a commit of the pull request whose tip this is, so naming another
    branch does not start a fresh count."""
    mine = records(root, branch)
    counted = {id(r) for r in mine if r.get("counts")}
    total = len(counted)
    if tip:
        tips = range_tips(repository or root, tip)
        keys = {(r.get("branch"), r.get("tip"), r.get("label"), r.get("attempt")) for r in mine}
        total += sum(1 for r in all_records(root) if r.get("counts") and r.get("tip") in tips
                     and (r.get("branch"), r.get("tip"), r.get("label"), r.get("attempt")) not in keys)
    return total


def _host():
    return hashlib.sha256(socket.gethostname().encode("utf-8")).hexdigest()[:12]


def alive(owner):
    """True when the dispatch that wrote a running record may still be running. A record written under another host
    name counts as alive, since its process cannot be asked and the machine's own name can change, as macOS's does
    on a network change: only its time limit and STALE expire it."""
    if not isinstance(owner, dict) or not isinstance(owner.get("pid"), int):
        return False
    if owner.get("host") != _host():
        return True
    pid = owner["pid"]
    if os.name == "posix":
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        except PermissionError:
            return True
        return True
    import ctypes   # Windows: os.kill would end the process, so ask whether it is still active instead
    handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
    if not handle:
        return False
    code = ctypes.c_ulong()
    ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
    ctypes.windll.kernel32.CloseHandle(handle)
    return code.value == 259


def running(record, now=None):
    """True while a record's dispatch may still be running: its outcome is "running", its start plus its time limit
    plus STALE has not passed, and its process is alive, or was started under another host name. The time covers a process id the system
    has given to another process since; a start that cannot be read is dead."""
    if record.get("outcome") != "running":
        return False
    try:
        started = datetime.datetime.strptime(record.get("started") or "", "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return False
    started = started.replace(tzinfo=datetime.timezone.utc).timestamp()
    limit = record.get("limit_seconds")
    limit = limit if type(limit) in (int, float) and limit > 0 else LIMIT
    if (time.time() if now is None else now) > started + limit + STALE:
        return False
    return alive(record.get("owner"))


def _start_lock(root):
    """A file lock, not a thread lock, so two dispatch processes in one working copy run their start checks in turn.
    The operating system frees it when its process dies."""
    folder = ledgers.git_dir(root) or pathlib.Path(root) / WORKTREES
    folder.mkdir(parents=True, exist_ok=True)
    return leases._Lock(folder, name=START_LOCK, wait=START_WAIT,
                        refusal="another dispatch in this working copy is still running its start checks; try again")


def cap(root, branch, manifest=None):
    """(cap, where it was set): a person's raise for the branch, else the review_gate entry's "cap", else 16."""
    raised = folder(root, branch) / "cap.json"
    if raised.is_file():
        try:
            value = json.loads(raised.read_text(encoding="utf-8")).get("cap")
        except (OSError, ValueError, AttributeError):
            value = None
        if isinstance(value, int) and value > 0:
            return value, f"raised for {branch} in {raised.relative_to(root).as_posix()}"
    if manifest is None:
        manifest = partlib.load_manifest(root)
    entry = next((e for e in manifest.get("parts", []) if e.get("use") == "review_gate"), {})
    if isinstance(entry.get("cap"), int) and entry["cap"] > 0:
        return entry["cap"], "the review_gate entry in workspace.json"
    return DEFAULT_CAP, "the default, until the review_gate entry in workspace.json sets one"


def raise_cap(root, branch, value):
    if not isinstance(value, int) or value < 1:
        raise DispatchError("a cap is a whole number of review sessions, 1 or more")
    path = folder(root, branch) / "cap.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"branch": branch, "cap": value,
                                "set": datetime.date.today().isoformat()}, indent=2) + "\n", encoding="utf-8")
    ledgers.record(root, str(path.resolve()))
    return path


def _path(root, record):
    return folder(root, record["branch"]) / f"{record['tip'][:12]}-{slug(record['label'])}-{record['attempt']}.json"


def _reread(root, record):
    """The record as its file holds it now, or as it was read when the file cannot be read again."""
    try:
        found = json.loads(_path(root, record).read_text(encoding="utf-8"))
    except (OSError, ValueError, KeyError, TypeError):
        return record
    return found if isinstance(found, dict) else record


def _write(root, record):
    """Write the record whole, through a file beside it, so a reader never sees half of one."""
    path = _path(root, record)
    with LOCK:
        path.parent.mkdir(parents=True, exist_ok=True)
        part = path.with_name(path.name + ".part")
        part.write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        os.replace(part, path)
        ledgers.record(root, str(path.resolve()))
    return path


def _scrub(text, places):
    """Text with each absolute place named replaced, so a record committed to the repository names no home folder."""
    if not isinstance(text, str):
        return text
    for place, name in places:
        if place:
            text = text.replace(place, name)
    return text


def _now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------- the worktree

def _make_worktree(root, repository, tip, label):
    place = pathlib.Path(root) / WORKTREES / f"dispatch-{tip[:12]}-{slug(label)}-{os.getpid()}-{threading.get_ident() % 10000}"
    if place.exists():
        shutil.rmtree(place, ignore_errors=True)
    place.parent.mkdir(parents=True, exist_ok=True)
    with LOCK:      # git takes a lock of its own on the repository's worktree list
        _git(repository, "worktree", "add", "--detach", "-q", str(place), tip)
    return place


def _remove_worktree(repository, place):
    with LOCK:
        _git(repository, "worktree", "remove", "--force", str(place), check=False)
        if place.exists():
            shutil.rmtree(place, ignore_errors=True)
        _git(repository, "worktree", "prune", check=False)


def _changed(place):
    """Paths in the worktree that differ from its checkout, untracked ones included, but the dispatch's own folder."""
    out = _git(place, "status", "--porcelain=v1", "-z", "--untracked-files=all")
    found = set()
    entries = out.split("\0")
    index = 0
    while index < len(entries):
        entry = entries[index]
        index += 1
        if len(entry) < 4:
            continue
        status, path = entry[:2], entry[3:]
        if status[0] in "RC":
            index += 1
        if not path.startswith(".dispatch/"):
            found.add(path)
    return found


def _digest(place, paths):
    found = {}
    for path in paths:
        file = pathlib.Path(place) / path
        found[path] = hashlib.sha256(file.read_bytes()).hexdigest() if file.is_file() else None
    return found


# ---------------------------------------------------------------- dispatch

def dispatch(root, name, tier, raw, tool="claude-code", label=None, whole_branch=False, base=None,
             repository=None, adapter=None, limit=LIMIT, grace=GRACE, manifest=None, round_name=None, branch=None):
    """Start one session from the template `name` at `tier`, wait for it, and return its record.

    raw: {input name: text}. label: what one session per tip is counted by; default the "dimension" input, or the
    template's name, or "whole-branch" for the whole-branch pass. repository: the git repository the commits are in,
    the workspace by default, or a repository pinned under src/. branch: the branch the session is recorded and
    counted under, by default the one checked out; on someone else's pull request, one named for it, such as
    pr-61. adapter: a test's stand-in for the agent tool."""
    root = pathlib.Path(root).resolve()
    repository = pathlib.Path(repository or root).resolve()
    manifest = manifest or partlib.load_manifest(root)
    template = load_template(root, name)
    if template.header.get("shell") == "yes":
        raise DispatchError(f"the template {name} needs a shell, and a dispatched session has none; send it as "
                            f"{template.header.get('page', 'its page')} says")
    if tier not in TIERS:
        raise DispatchError(f'"{tier}" is not a tier; the tiers are {", ".join(TIERS)}')
    if template.fixed_tier and tier != template.tier:
        raise DispatchError(f"the template {name} runs at the {template.tier} tier only, not {tier}")
    if TIERS.index(tier) < TIERS.index(template.tier):
        raise DispatchError(f"the template {name} never runs below the {template.tier} tier, so not at {tier}")
    binding = (manifest.get("tiers") or {}).get(tier) or {}
    model, effort = binding.get("model"), binding.get("effort")
    if not model or not effort:
        raise DispatchError(f'the manifest\'s "tiers" gives the {tier} tier no model or effort, so nothing can start')
    if tool not in ADAPTERS:
        raise DispatchError(f'"{tool}" is not an agent tool with an adapter; they are {", ".join(ADAPTERS)}')
    if adapter is None and tool not in DISPATCHES:
        raise DispatchError(f"a dispatch starts {', '.join(DISPATCHES)} only: the manifest's tier binding names "
                            f"Claude Code models, so a {tool} session could not run at the tier's model. Its "
                            f"adapter reads its recorded output; see the README's limits")
    adapter = adapter or ADAPTERS[tool]
    values = resolve(root, template, raw, repository)
    values["tier"] = tier
    prompt = template.fill(values)
    branch = branch or branch_of(root)
    tip = values.get("tip commit") or _git(repository, "rev-parse", "HEAD").strip()
    label = label or ("whole-branch" if whole_branch else values.get("dimension") or name)

    try:
        with LOCK, _start_lock(root):
            record, record_path, writes, carries = _start(root, template, name, tier, model, effort, adapter, values,
                                                          prompt, branch, tip, label, whole_branch, base, round_name,
                                                          manifest, repository, limit)
    except leases.LeaseError as error:
        raise DispatchError(str(error))
    return _run(root, repository, template, values, record, record_path, writes, carries, adapter, model, effort,
                prompt, label, tip, limit, grace)


def _start(root, template, name, tier, model, effort, adapter, values, prompt, branch, tip, label, whole_branch,
           base, round_name, manifest, repository=None, limit=LIMIT):
    """The checks before a session starts, and its first record, under the thread lock and the file lock. A running
    record whose dispatch is gone, or is past its time limit and STALE, counts as a failed attempt."""
    writes = []
    for key in PLACEHOLDER.findall(template.header.get("writes", "")):
        writes += split_paths(values[key])
    carries = []
    for key in PLACEHOLDER.findall(template.header.get("carries", "")):
        carries += split_paths(values[key])
    for path in carries:
        if not (root / path).is_file():
            raise DispatchError(f"{path} is not a file in the working copy, so it cannot be carried to the session")
    for path in writes:
        if (root / path).exists() and path not in carries:
            raise DispatchError(f"{path} exists already; a dispatch writes a new record, so give a new path")

    earlier = all_records(root)
    here = [r for r in earlier if r.get("tip") == tip and r.get("label") == label]
    if any(running(r) for r in here):
        raise DispatchError(f"{label} at {tip[:12]} has a session running now; wait for it to end")
    # A dispatch writes its last record before its process ends. So a record read as running, whose process was dead
    # at the check just above, is read again now: it may have been closed between the first read and that check.
    here = [_reread(root, r) if r.get("outcome") == "running" else r for r in here]
    if any(r.get("outcome") == CLOSED for r in here):
        raise DispatchError(f"{label} already has a closed reply at {tip[:12]}: one session per dimension per tip. "
                            f"A new tip gets a new session")
    if len(here) >= 2:
        raise DispatchError(f"{label} at {tip[:12]} had its first session and its one retry; neither closed, so it "
                            f"is not complete")
    if whole_branch and any(r.get("whole_branch") and r.get("label") != label for r in earlier if r.get("tip") == tip):
        raise DispatchError(f"the tip {tip[:12]} already has its whole-branch pass; a mark needs one, and no more")
    if template.counts:
        count, (limit_cap, where) = used(root, branch, tip, repository), cap(root, branch, manifest)
        if count >= limit_cap:
            raise DispatchError(f"the branch {branch} has used {count} of its {limit_cap} review sessions ({where}), "
                                f"so no session starts. The loop stops for the person, who raises the cap for this "
                                f"branch with `python3 ws.py review cap N` from a terminal, or ends the review")

    repository = pathlib.Path(repository or root)
    within = "." if repository.resolve() == pathlib.Path(root).resolve() else \
        repository.resolve().relative_to(pathlib.Path(root).resolve()).as_posix()
    record = {"version": 1, "template": name, "label": label, "branch": branch, "tip": tip, "base": base,
              "repository": within, "worktree": None,
              "round": round_name, "tier": tier, "model": model, "effort": effort, "tool": adapter.name,
              "attempt": len(here) + 1, "counts": template.counts, "whole_branch": bool(whole_branch),
              "inputs": {k: v for k, v in values.items() if k != "tier"}, "prompt": prompt,
              "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
              "session": None, "started": _now(), "limit_seconds": limit, "ended": None, "duration_seconds": None,
              "outcome": "running", "reply": None, "usage": None, "transcript_sha256": None, "writes": writes,
              "reported_model": None, "owner": {"pid": os.getpid(), "host": _host()}}
    record_path = _write(root, record)
    return record, record_path, writes, carries


def _run(root, repository, template, values, record, record_path, writes, carries, adapter, model, effort, prompt,
         label, tip, limit, grace):
    place = _make_worktree(root, repository, tip, label)
    scratch = pathlib.Path(tempfile.mkdtemp(prefix="ws-dispatch-"))
    try:
        for path in carries:
            target = place / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / path, target)
            _git(place, "add", "-N", "--", path, check=False)
        if pathlib.Path(repository).resolve() != pathlib.Path(root).resolve():
            # A pinned repository's folder holds none of the workspace's pages: bring the plan, the guide and every
            # page the prompt names, so the reviewer can read them.
            named = set(re.findall(r"\b((?:docs/|AGENTS\.md|INDEX\.md)[\w./-]*\.md|AGENTS\.md|INDEX\.md)", prompt))
            for key, spec in template.inputs.items():
                if spec.kind in ("path", "paths"):
                    named.update(split_paths(values.get(key)))
            for path in sorted(named):
                if (root / path).is_file() and not (place / path).exists():
                    (place / path).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(root / path, place / path)
        if template.header.get("diff") == "yes":
            start = values.get("base commit")
            span = [start, values["tip commit"]] if values.get("tip commit") and not carries else [start]
            diff = _git(place, "diff", "--ignore-submodules=none", *span) if start else ""
            (place / ".dispatch").mkdir(exist_ok=True)
            (place / DIFF).write_text(diff, encoding="utf-8")
        before = _digest(place, carries)
        settings = adapter.settings(bool(writes))
        settings_file = scratch / "settings.json"
        if settings is not None:
            settings_file.write_text(json.dumps(settings), encoding="utf-8")
        env = dict(os.environ)
        env[ENVIRONMENT] = record_path.name
        argv = adapter.command(model, effort, bool(writes), settings_file)
        try:
            lines, timed_out, seconds = run_session(argv, prompt, place, env, limit,
                                                    lambda events: adapter.ended(events), grace)
        except OSError as error:      # nothing started: no attempt is used, and nothing counts against the cap
            record["outcome"] = "not started"
            with LOCK:
                record_path.unlink()
            raise DispatchError(f"the agent tool did not start, so no session was used: {error}")
        found = adapter.read(_events(lines))
        reply = found["reply"]
        closed = replied(template, values, reply)
        outcome = "timed-out" if timed_out else (CLOSED if closed else "no-closed-report")
        if writes and outcome == CLOSED:
            changed = _changed(place)
            after = _digest(place, carries)
            stray = sorted(p for p in changed - set(writes) if p not in carries or before.get(p) != after.get(p))
            missing = [p for p in writes if not (place / p).is_file()]
            if stray:
                outcome = "refused-writes"
                reply = (reply or "") + f"\n\n[dispatch: refused; the session changed {', '.join(stray)}, which it " \
                                        f"may not write. Nothing was copied back.]"
            elif missing:
                outcome = "no-closed-report"
            else:
                for path in writes:
                    target = root / path
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(place / path, target)
                    ledgers.record(root, str(target.resolve()))
        transcript = adapter.transcript(found["session"]) if found["session"] else None
        places = [(str(place), "."), (str(place.resolve()), "."), (str(pathlib.Path.home()), "~")]
        record.update(session=found["session"], ended=_now(), duration_seconds=seconds, outcome=outcome,
                      worktree=place.name,
                      reported_model=found["model"],
                      reply=_scrub(reply, places), usage=found["usage"],
                      transcript_sha256=hashlib.sha256(transcript.read_bytes()).hexdigest()
                      if transcript and transcript.is_file() else None)
        _write(root, record)
        return record
    finally:
        _remove_worktree(repository, place)
        shutil.rmtree(scratch, ignore_errors=True)
        if record["outcome"] == "running":
            record.update(outcome="failed", ended=_now())
            _write(root, record)


def replied(template, values, reply):
    """True when a reply is a closed report. A review template's reply is judged by the rule `ws.py review collect`
    judges it by (wslib/collect.py), so a reply the collector would count not complete gets its one retry here, and
    never closes the dimension at the tip; a teach-back grader's also by wslib/teachback.py's judge; any other
    template's by its closing lines alone. All read the closing lines by one rule, Template.unclosed: each once among
    the reply's last 12 lines that hold text."""
    from . import collect as collects      # collect reads this module's records and adapters
    if template.name in collects.REVIEWED:
        return collects.judge(template, values, reply)[0]
    if template.name.startswith("teach-back-"):
        from . import teachback as teachbacks
        return template.closed(reply, values) and teachbacks.judge(template.name, values, reply)[1] is None
    return template.closed(reply, values)


def parse_inputs(pairs):
    raw = {}
    for pair in pairs:
        name, cut, value = pair.partition("=")
        if not cut:
            raise DispatchError(f'--input takes NAME=VALUE, such as "base commit=abc1234", not "{pair}"')
        if name.strip() in raw:
            raise DispatchError(f'--input gives "{name.strip()}" twice')
        raw[name.strip()] = value
    return raw


def describe(record):
    took = f"{record['duration_seconds']}s" if record.get("duration_seconds") is not None else "-"
    return (f"{record['label']} (attempt {record['attempt']}): {record['outcome']}, {record['tier']} tier, "
            f"{record['model']} at {record['effort']}, {took}")


def pinned(root, path):
    """A repository pinned under src/, by its path: the folder must be inside src/ and hold its own git repository."""
    relative = _relative(path, "repository")
    folder = pathlib.Path(root) / relative
    if not relative.startswith("src/") or not (folder / ".git").exists():
        raise DispatchError(f"--repository {path} is not a repository checked out under src/")
    return folder


def command(root, args):
    repository = pinned(root, args.repository) if args.repository else None
    record = dispatch(root, args.template, args.tier, parse_inputs(args.input), tool=args.tool,
                      whole_branch=args.whole_branch, repository=repository, branch=args.branch)
    print(describe(record))
    if record.get("reply"):
        print()
        print(record["reply"])
    return 0 if record["outcome"] == CLOSED else 1


if __name__ == "__main__":   # pragma: no cover
    sys.exit("run it as python3 ws.py dispatch")
