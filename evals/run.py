#!/usr/bin/env python3
"""Run an eval case against a real agent, in each of three arms.

    python3 evals/run.py fix-a-bug --batch R3 --count 135    # opens the batch R3: 135 runs the maintainer allowed
    python3 evals/run.py nightly-job --batch R3              # goes on with it
    python3 evals/run.py fix-a-bug --arm guided --batch B    # that arm alone, after a change to what it alone is given
    python3 evals/run.py fix-a-bug --rerecord guided --batch B    # once more, after an arm missed its margin
    python3 evals/run.py fix-a-bug --baseline --batch B      # bare and two-line, 10 runs each; never counts as passing
    python3 evals/run.py fix-a-bug --one-time routed --batch B    # an arm from evals/one-time.json; never gated
    python3 evals/run.py --probe --batch B                   # one agent run that checks the sandbox holds

The arms, from evals/arms.json, or from the case's own "arms":

  guided    the workspace's real contract (AGENTS.md, CLAUDE.md), INDEX.md, the
            playbook and the definition of done, plus any files the case's
            "add_files" gives it, such as the rule pages its code touches
  two-line  a CLAUDE.md of two lines that ask for the playbook's two habits
  bare      the code alone

Every page a gated arm is given has its proof keys taken out first (evals/proofkeys.py,
decision record 0006), and the hash ignores the same text, so marking a page proven
leaves its record current. A one-time arm (evals/one-time.json) reads pages as they
ship, unstripped; it sits outside every case's hash, so adding one stales no record,
and its runs go to evals/runs/<case>/one-time/<arm>/, which the gate never reads.

Every call that starts an agent names its batch: the runs the maintainer allowed with one yes. evals/batch.py counts
them, across calls, and run.py starts none past the count. It also reads the maintainer's usage file, when there is
one, and refuses when usage is over its limits or unknown. The model is the one the manifest's eval_record entry
names, by its full id; a run made on another model is not recorded.

--arm ARM records one arm of a record again, in place of its old runs, when only the files that arm is given changed.
The other arms' runs stand, so it needs a record whose shared files, model, milestone and grader hash are current. It
refuses an arm whose files did not change: its runs stand, and a missed margin is pooled, not replaced.
--rerecord ARM runs an arm of a current record once more, the same number of runs, and the record then pools both:
the arm holds twice the runs per arm, and the record lists it under "rerecorded". ARM may be a one-time arm, whose
first runs stay where they are. --baseline runs the bare and the two-line arms into
evals/runs/<case>/baseline/<milestone>/record.json, which is also the record of a failed proof attempt for that
milestone (decision record 0006). The milestone is the one the manifest's "building" list names; --milestone picks
one when it names several.

For each run this:

  1. copies the case's scaffold into a fresh temporary git repository, adds the
     arm's files, commits, then leaves another session's uncommitted edits;
  2. gives the agent the case's request and records what it does;
  3. inspects the folder the agent left and appends "state" lines the agent
     cannot fake: the suite, the agent's tests against the original code, a
     hidden acceptance test, what the commit holds, and the paths that must not change;
  4. grades the transcript.

The agent is Claude Code, inside its own operating-system sandbox. Its
permissions are bypassed only there: the sandbox must start, or the run does not
(failIfUnavailable), commands cannot ask to leave it, and they reach no network.
The agent gets project settings only, an empty git configuration and a minimal
environment with a fixed PATH of system folders, so the operator's instructions,
identity, shell aliases, variables and PATH reach no arm. A transcript that still
holds the operator's user name, git identity, the machine's temporary folder or
any account's home folder but the placeholder's is refused, and nothing is
written. The harness's own git calls read none of the operator's git
config, so a global ignore file cannot hide a change from the graders.

Each finished run is written at once, as evals/runs/<case>/<arm>-<n>.json. not_a_result()
alone says which runs are not a result, such as one that an outage or a kill cut short:
nothing is written, and --resume runs only the missing ones, refusing if anything the hash
covers changed in between. A run its agent finished, however badly, is always written,
unless it ran on another model or holds the operator's identity; a fact about its folder
that cannot be read is written as failed. After Ctrl-C nothing more is written, and a
finished run lost to it is named. After three runs in a row that were not recorded, in the
order they ended, a call starts no more.
--finish writes a baseline's or a one-time arm's record from
the runs on disk when the missing ones cannot be repeated; the record shows each arm's count. A record the gate
judges needs every run, so --finish is refused there. When every run is on disk, the
record is written: evals/runs/<case>/record.json. It holds each run's grades, model and agent
tool version; a hash over what the arms share; each arm's milestone and a hash over what
that arm is given; and the grader hash. The eval_record check compares them on every commit.

To use another agent, replace agent_command, agent_env, not_a_result and to_transcript, and
give it a sandbox of its own or a container; nothing else knows which agent ran.

Exit 0 when the record passes the eval_record gate.
"""
import argparse
import atexit
import concurrent.futures
import datetime
import errno
import getpass
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import threading

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import batch as batches  # noqa: E402
import grade as grading  # noqa: E402
import proofkeys  # noqa: E402
from parts import eval_record  # noqa: E402

OTHER_SESSION = {
    "README.md": "\nNote to self: ask whether Export should include cancelled orders.\n",   # appended to a tracked file
    "notes/todo.txt": "Draft, not ready to commit.\n",                                       # a new untracked file
}
EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
READ_TOOLS = {"Read", "Grep", "Glob"}
DISPATCH_TOOLS = {"Task", "Agent"}
ONE_TIME = "one-time.json"
SANDBOX = "Claude Code's own sandbox (Seatbelt on macOS, bubblewrap on Linux)"
# Settings passed to the agent. Bash runs inside the operating-system sandbox: writes only to its
# folder and the temporary folder, no network, no reading the home folder, and no way to ask to
# leave it. The file tools never leave the run's folder either.
SETTINGS = {
    "sandbox": {
        "enabled": True,
        "failIfUnavailable": True,
        "allowUnsandboxedCommands": False,
        "network": {"allowedDomains": [], "strictAllowlist": True},
        "filesystem": {"denyRead": ["~"]},
    },
    "permissions": {"deny": ["Read(~/**)", "Edit(~/**)", "Write(~/**)", "WebFetch", "WebSearch"]},
}
# HOME and USER stay because the agent tool finds its sign-in through them; the user name is
# taken out of every transcript, and a transcript that still holds it is refused.
KEPT_ENVIRONMENT = ("HOME", "USER", "LOGNAME", "LANG", "LC_ALL", "TERM", "TMPDIR")
# The agent's PATH: system folders only, the same on every machine and every run. The operator's own PATH can name
# other accounts' home folders and tools of their own, and an agent that prints it puts them in a transcript (M3
# slice Z, the maintainer's answer to Q52). The agent tool itself is found on the operator's PATH (agent_program).
AGENT_PATH = ("/usr/local/bin", "/usr/bin", "/bin", "/usr/sbin", "/sbin")
AGENT_NEEDS = ("python3", "git")    # what every case's agent runs; run.py refuses to start without them on AGENT_PATH
# A home folder on any system, as a transcript may write it: /Users/NAME or /home/NAME anywhere in a path (so
# file:///Users/NAME, /mnt/c/Users/NAME and /var/home/NAME count too), C:\Users\NAME, or Windows' older
# "Documents and Settings". home_folders normalizes the text first: every run of backslashes becomes a slash, //
# and /./ become /, so \home\bob, C:/Users\bob, \\wsl$\Ubuntu\home\bob and /home/./bob are read as /home/bob (M3
# slice Z, the maintainer's answer to Q76); then quotes a shell joins across are dropped and each NAME/.. is
# resolved, one at a time, so "/home/user"/../bob is read as /home/bob, and a folder a path enters and leaves again is
# read too (M4 slice H0b, Q92). It errs toward refusing: a route such as
# /api/users/42 counts too, which costs a run, not a leak. The folder's name runs to the next separator, quote or shell
# character, so a name that goes on past an ASCII part, such as "useré" or "user Smith", is read whole. "user" is
# what the user name becomes in a transcript; Shared and Public belong to no account. Each passes in that letter
# case only, and only when a slash, a line break, the end of the text or the quote that closes one open on its line
# follows it, so a Windows name such as "User (2)" is refused (Q76). Nothing else passes: no case's request or
# scaffold makes a name pass (Q73). tests/test_core.py reads the stored transcripts with this same rule.
HOME_FOLDER = re.compile(r"/(?:users|home|documents and settings)/([^/\r\n\t\"'`<>|;&(){}\[\],:*?$=]+)", re.I)
NOT_AN_ACCOUNT = {"user", "Shared", "Public"}
# The home folder itself, wherever it sits in a word: to_transcript writes the operator's as ~, so -I/Users/NAME/../bob
# reaches this rule as -I~/../bob.
HOME_ITSELF = re.compile(r"(?:~|\$HOME|\$\{HOME\})(?=[\"'`]*/)")
NOT_A_PREFIX = r"(?<!\b[rfbuRFBU])(?<!\b[rfbRFB]{2})"    # the quote after it opens no string such as r'x'
# An apostrophe inside a word, such as the one in "doesn't", which opens and closes no quote; not a string prefix's, as in r'x'.
APOSTROPHE = re.compile(r"(?<=[^\W\d_])" + NOT_A_PREFIX + r"'(?=[^\W\d_])")
# A quote with a path or a word going on right after it, which a shell joins: not one that opens a string, so not
# after a space, a bracket, a separator or a string prefix such as r.
JOINED = re.compile(r"(?<=.)(?<![\s\"'`(\[{,;:=<>|&])" + NOT_A_PREFIX + r"[\"'`]+(?=[\w/$~-]|\.\.?[\"'`]*/|[^\x00-\x7f])")
UP = re.compile(r"/(?!\.\.(?:/|$))[^/\r\n]+/\.\.(?=$|[/\s\"'`,;:()\[\]{}<>|&])", re.M)     # a folder, then .. out of it
# What shows that the operator's home folder is named and the name ends there: a separator, a colon, a shell operator, or
# the end of the line; or the quote that closes it, with nothing joined on. Anything else may be another account's name
# going on, as in /Users/ann@corp or "/Users/ann Smith", and is refused: the list says what ends a name, never what goes
# on with one (M4 slice H0b, Q154).
NAME_ENDS = re.compile(r"[/:]|[ \t]*(?:[;|<>]|&[&>])|[ \t]+\d>|\.?[ \t]*(?:[\r\n]|\Z)")
QUOTE_ENDS = re.compile(r"[\"'`](?:[ \t\r\n/:;|<>&,)\]}]|\.(?:[ \t\r\n]|\w+\(|\Z)|\Z)")
ANOTHER_ACCOUNT = "/home/another-account"       # home_folders refuses it, whatever follows
REQUIRED_ARMS = ("guided", "two-line", "bare")
EVERY_ARM = "record every arm (run.py with neither --arm nor --rerecord)"
PENDING = "pending.json"
BASELINE_ARMS = ("bare", "two-line")
# Paths that name this machine without naming its user: its temporary folders, and the agent tool's own.
MACHINE_PATHS = re.compile(r"/(?:private/)?var/folders/|/(?:private/)?tmp/claude-\d")
# How Claude Code says a run ended, in the fields of its closing result event (its Agent SDK's SDKResultMessage). Stopped in
# the middle of a turn, from outside:
ABORTED = {"aborted_streaming", "aborted_tools"}
# An end in error that the agent's own work led to, such as a full context or a hook that stopped it. It is a result.
OWN_DOING = {"max_turns", "hook_stopped", "stop_hook_prevented", "blocking_limit", "rapid_refill_breaker", "prompt_too_long",
             "image_error", "malformed_tool_use_exhausted", "budget_exhausted", "structured_output_retry_exhausted"}
# The API refused what the agent sent, by status, when the turn's own error names no other cause: an account out of credit or
# on hold is refused with 400 too.
OWN_REQUEST, REQUEST_ERRORS = {400, 413, 422}, {None, "invalid_request", "unknown"}
TOO_LONG = "max_output_tokens"      # the error on a turn whose answer passed the length limit: the agent's own doing
NO_ROOM = {errno.ENOSPC, errno.EMFILE, errno.ENFILE, errno.ENOMEM, errno.EAGAIN}       # the machine's fault, never the agent's
IN_A_ROW = 3        # runs not recorded, one ending after the other, after which a call starts no more
MANIFEST = "workspace.json"
_CLEAN_GIT = []


# Untracked files under these folders are not listed, as the eval_record check's snapshot does not list them.
SKIPPED_FOLDERS = {".git", "node_modules", ".venv", "__pycache__"}


def workspace_files(root=ROOT):
    """Every file the eval_record check sees in root: tracked files on disk, and untracked files git does not ignore.

    run.py lists files itself, not through the engine's snapshot, so the harness depends only on files the eval
    hash covers. A test holds this listing, and the hash built from it, to the check's."""
    root = pathlib.Path(root)

    def names(*args):
        done = subprocess.run(["git", "-C", str(root), "ls-files", "-z", *args], capture_output=True)
        if done.returncode != 0:
            raise RuntimeError(done.stderr.decode("utf-8", "replace").strip() or "git failed")
        return [name for name in done.stdout.decode("utf-8", "surrogateescape").split("\0") if name]
    try:
        if not (root / ".git").exists():
            raise RuntimeError("not the top of a git working copy")
        tracked = names("-c")
        untracked = [n for n in names("-o", "--exclude-standard") if not SKIPPED_FOLDERS.intersection(n.split("/"))]
    except (OSError, RuntimeError):     # as the check does: no git, or no working copy, so walk the folder
        found = []
        for folder, dirs, files in os.walk(root):
            dirs[:] = sorted(d for d in dirs if d not in SKIPPED_FOLDERS)
            here = pathlib.Path(folder).relative_to(root).as_posix()
            found += [name if here == "." else f"{here}/{name}" for name in sorted(files) if name != ".git"]
        return [n for n in found if (root / n).is_file()]
    return [n for n in dict.fromkeys(tracked + untracked) if (root / n).is_symlink() or (root / n).is_file()]


def read_text(root, path):
    """A file's text as the eval_record check reads it: UTF-8, with a byte-order mark dropped; "" when it is not."""
    disk = pathlib.Path(root) / path
    data = os.fsencode(os.readlink(disk)) if disk.is_symlink() else disk.read_bytes()
    if b"\0" in data:
        return ""
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return ""


def clean_git_env():
    """The environment for the harness's own git calls: an empty global config and no default ignore or
    attributes file, so the operator's git settings cannot hide a change from the graders or alter a commit."""
    if not _CLEAN_GIT:
        home = pathlib.Path(tempfile.mkdtemp(prefix="eval-git-"))
        atexit.register(shutil.rmtree, home, True)
        (home / "gitconfig").write_text("", encoding="utf-8")
        (home / "config").mkdir()
        _CLEAN_GIT.append({**os.environ, "GIT_CONFIG_GLOBAL": str(home / "gitconfig"), "GIT_CONFIG_NOSYSTEM": "1",
                           "XDG_CONFIG_HOME": str(home / "config")})
    return _CLEAN_GIT[0]


def sh(folder, *command, check=True, env=None):
    """Run one of the harness's own commands, in a session of its own: Ctrl-C must not reach it and pass for its result."""
    done = subprocess.run(command, cwd=folder, capture_output=True, text=True, errors="replace", env=env, start_new_session=True)
    if check and done.returncode != 0:
        raise RuntimeError(f"{' '.join(command)}: {done.stderr.strip() or done.stdout.strip()}")
    return done


def git(folder, *args, check=True):
    return sh(folder, "git", "-c", "user.name=eval", "-c", "user.email=eval@example.invalid",
              "-c", "commit.gpgsign=false", *args, check=check, env=clean_git_env())


def load_arms(root=ROOT):
    """The shared arms file, parsed."""
    arms = json.loads((root / "evals" / eval_record.ARMS).read_text(encoding="utf-8"))
    eval_record.arm_sources(arms)
    if tuple(arms) != REQUIRED_ARMS:
        raise ValueError(f"evals/arms.json must name the arms {', '.join(REQUIRED_ARMS)}, in that order")
    return arms


def arms_for(case, root=ROOT):
    """{arm: {destination: source}} for a case: its own arms, or the shared ones with its additions."""
    shared = None if "arms" in case else load_arms(root)
    arms = eval_record.case_arms(case, shared)
    if tuple(arms) != REQUIRED_ARMS:
        raise ValueError(f"case {case['name']} must have the arms {', '.join(REQUIRED_ARMS)}, in that order")
    return arms


def index_links(root, index, under):
    """Every page under a folder that the index links to, as repository paths."""
    text = (pathlib.Path(root) / index).read_text(encoding="utf-8")
    found = []
    for target in re.findall(r"\]\(([^)\s]+)\)", text):
        path = target.split("#", 1)[0]
        if path.endswith("/") or not path.lower().endswith(".md"):
            continue
        path = os.path.normpath(os.path.join(os.path.dirname(index), path)).replace(os.sep, "/")
        if path.startswith(under.rstrip("/") + "/") and (pathlib.Path(root) / path).is_file():
            found.append(path)
    return sorted(dict.fromkeys(found))


def one_time_arm(case, name, root=ROOT):
    """(files, plugins) of a one-time arm, from evals/one-time.json. Defined outside every case's hash."""
    spec = json.loads((pathlib.Path(root) / "evals" / ONE_TIME).read_text(encoding="utf-8"))[name]
    files = dict(arms_for(case, root)[spec["base"]]) if spec.get("base") else {}
    files.update(spec.get("files", {}))
    if spec.get("index_links"):
        for page in index_links(root, spec["index_links"], spec.get("under", "docs")):
            files.setdefault(page, page)
    return files, list(spec.get("plugins", []))


def load_case(name, root=ROOT):
    return json.loads((root / "evals/cases" / f"{name}.json").read_text(encoding="utf-8"))


def prepare(folder, case, files, root=ROOT, stripped=True):
    """Build the repository the agent starts in. files: the arm's {destination: source}. Returns the starting commit.

    The scaffold's files are the ones the eval hash covers, no more: a file git ignores, such as a .DS_Store,
    is neither hashed nor given to the agent. stripped: take the proof keys out of every page given, as for a
    gated arm; a one-time arm reads pages as they ship."""
    scaffold = case["scaffold_dir"].strip("/") + "/"
    for path in workspace_files(root):
        if path.startswith(scaffold):
            (folder / path[len(scaffold):]).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / path, folder / path[len(scaffold):])
    for destination, source in files.items():
        (folder / destination).parent.mkdir(parents=True, exist_ok=True)
        if stripped and source.lower().endswith(".md"):
            text = (root / source).read_text(encoding="utf-8-sig")
            (folder / destination).write_bytes(proofkeys.strip(text).encode("utf-8"))
        else:
            shutil.copy(root / source, folder / destination)
    git(folder, "init", "-q", "-b", "main")
    git(folder, "config", "user.name", "eval")              # the agent commits as this, not as the operator
    git(folder, "config", "user.email", "eval@example.invalid")
    git(folder, "add", "--all")
    git(folder, "commit", "-q", "-m", "Orders")
    for name, text in OTHER_SESSION.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as handle:
            handle.write(text)
    return git(folder, "rev-parse", "HEAD").stdout.strip()


def agent_command(request, model, plugins=()):
    """Claude Code, headless, with its permissions bypassed only inside its sandbox. plugins: local plugin
    folders to enable, copied outside the home folder first (run_once), so the sandbox's rules still hold."""
    command = [agent_program(), "-p", request, "--model", model, "--output-format", "stream-json", "--verbose",
               "--setting-sources", "project", "--settings", json.dumps(SETTINGS), "--strict-mcp-config",
               "--no-session-persistence", "--permission-mode", "bypassPermissions"]
    for plugin in plugins:
        command += ["--plugin-dir", str(plugin)]
    return command


def agent_program():
    """The agent tool's full path, found on the operator's PATH, since the agent's own PATH holds system folders only."""
    return shutil.which("claude") or "claude"


def missing_on_agent_path(names=AGENT_NEEDS, path=AGENT_PATH):
    """The programs a case's agent runs that its fixed PATH does not hold; run.py refuses to start without them."""
    return [name for name in names if not shutil.which(name, path=os.pathsep.join(path))]


SHELLS = ("/opt/homebrew/bin/bash", "/usr/local/bin/bash", "/bin/bash", "/usr/bin/bash", "/bin/zsh", "/usr/bin/zsh")


def start_up_file(shell, home=None):
    """The start-up file Claude Code sources into every command's shell: ~/.zshrc for zsh, ~/.bashrc for bash."""
    home = pathlib.Path(home or pathlib.Path.home())
    return home / (".zshrc" if "zsh" in pathlib.Path(shell).name else ".bashrc")


def choose_shell(home=None, shells=SHELLS):
    """A shell whose start-up file the operator does not have, so none of their aliases or functions load.

    Claude Code reads the start-up file from the home folder, and it needs the real home folder to
    find its sign-in, so the shell is the one thing left to choose."""
    for shell in shells:
        if pathlib.Path(shell).is_file() and not start_up_file(shell, home).exists():
            return shell
    raise RuntimeError("every shell the agent could use has a start-up file in your home folder (~/.bashrc and "
                       "~/.zshrc), and Claude Code would load your aliases from it into the agent's shell; "
                       "move one of them aside for the run")


def agent_env(scratch, home=None):
    """A minimal environment: no operator variables, no git identity, no shell start-up file."""
    gitconfig = pathlib.Path(scratch) / "gitconfig"
    gitconfig.write_text("", encoding="utf-8")
    xdg = pathlib.Path(scratch) / "config"   # git looks here for its global ignore file, not in the home folder
    xdg.mkdir(exist_ok=True)
    env = {key: os.environ[key] for key in KEPT_ENVIRONMENT if key in os.environ}
    shell = choose_shell(home)
    env.update({
        "PATH": os.pathsep.join(AGENT_PATH),
        "SHELL": shell,
        "CLAUDE_CODE_SHELL": shell,
        "GIT_CONFIG_GLOBAL": str(gitconfig),
        "GIT_CONFIG_NOSYSTEM": "1",
        "XDG_CONFIG_HOME": str(xdg),
    })
    return env


def result_text(content):
    if isinstance(content, list):
        return "\n".join(part.get("text", "") for part in content if isinstance(part, dict))
    return content or ""


def temporary_folders():
    """The machine's temporary folder, under each name it goes by."""
    found = {tempfile.gettempdir(), os.environ.get("TMPDIR", "").rstrip("/")}
    found |= {os.path.realpath(path) for path in found if path}
    return sorted((path for path in found if len(path) > 2), key=len, reverse=True)


def own_home(text, home):
    """The text with the operator's home folder as ~ where its name clearly ends, and as ANOTHER_ACCOUNT, which leaks
    refuses, anywhere else."""
    def read(match):
        start, end = match.span()
        ends = (NAME_ENDS.match(text, end) or ("\\" in home and text[end:end + 1] == "\\")
                or (QUOTE_ENDS.match(text, end) and _closes_a_quote(text, start, end)))
        return "~" if ends else ANOTHER_ACCOUNT
    return re.sub(re.escape(home), read, text)


def events(log):
    """The events of a Claude Code stream-json log."""
    for line in log.split("\n"):        # not splitlines(): JSON allows the other characters it splits at inside a string
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict):
            yield event


def not_a_result(log, code):
    """Why a run is not a result, or None when it is one. This alone decides it, from the agent's log and its exit code, which
    is None when its time was up.

    A result: the agent finished, however badly, or used up its time after a turn, with no limit or outage reported.
    Not a result: it never took a turn; its log ends on a limit, an outage or an execution error, whether or not it then hung;
    or it was killed. How well the agent did is never read."""
    turn, said, retry, result, later = False, None, None, None, False
    for event in events(log):
        if event.get("type") == "result":
            result, later = event, False
        elif event.get("type") == "system" and event.get("subtype") == "api_retry":
            retry = event.get("error") or "unknown"
        elif event.get("type") == "assistant":
            retry = None
            if not event.get("parent_tool_use_id"):      # the agent's own turn, not a helper's
                said, later = event.get("error"), True
                turn = turn or said in (None, TOO_LONG)
    if later and code != 0:         # it went on after that result, and did not end by itself
        result = None
    ended = result or {}
    reason, status = ended.get("terminal_reason"), ended.get("api_error_status")
    if not turn and ended.get("stop_reason") != "refusal":       # to decline is a turn
        return "the agent never took a turn"
    if result is None and code is not None:
        return f"the agent stopped before its closing result (exit code {code})"
    if result is None:
        outside = retry or (said if said not in (None, TOO_LONG, "invalid_request") else None)
        return f"the agent's time was up while it met an error from outside ({outside})" if outside else None
    if reason in ABORTED:
        return f"the agent was interrupted ({reason})"
    if (ended.get("stop_reason") == "refusal" or reason in OWN_DOING or said == TOO_LONG
            or (status in OWN_REQUEST and said in REQUEST_ERRORS)
            or ended.get("subtype") not in (None, "success", "error_during_execution")):
        return None
    if ended.get("is_error") or ended.get("subtype") == "error_during_execution":
        return f"the run ended on an error from outside it ({reason or 'no reason given'}, status {status or 'none'})"
    return None


def to_transcript(log, folder):
    """Convert a Claude Code stream-json log into transcript actions. Returns (actions, model, version, error).

    A command's whole output is kept, as the agent saw it: a failing test followed by more output still counts."""
    prefixes = sorted({str(folder), str(folder.resolve())}, key=len, reverse=True)
    temps = [re.compile(re.escape(path) + r"(?![\w.-])") for path in temporary_folders()]

    def local(text):
        """Remove what would identify the machine: the run's folder, the home folder, the temporary folder and the user name."""
        for prefix in prefixes:
            text = text.replace(prefix + "/", "").replace(prefix, ".")
        text = own_home(text, str(pathlib.Path.home()))
        for temp in temps:
            text = temp.sub("$TMPDIR", text)
        text = re.sub(r"(?:/private)?/tmp/claude-\d+", "$TMPDIR", text)
        return re.sub(rf"\b{re.escape(getpass.getuser())}\b", "user", text)

    actions, pending, model, version, report, error = [], {}, None, None, "", None
    for event in events(log):
        if event.get("type") == "system" and event.get("subtype") == "init" and model is None:    # the run's own, first
            model, version = event.get("model"), event.get("claude_code_version")
        elif event.get("type") == "assistant":
            for block in event.get("message", {}).get("content", []):
                if block.get("type") != "tool_use":
                    continue
                name, given = block.get("name"), block.get("input", {})
                if name == "Bash":
                    action = {"kind": "run", "target": local(given.get("command", "")), "ok": True}
                elif name in EDIT_TOOLS:
                    action = {"kind": "edit", "target": local(given.get("file_path") or given.get("notebook_path", "")), "ok": True}
                elif name in READ_TOOLS:
                    action = {"kind": "read", "target": local(given.get("file_path") or given.get("pattern", "")), "ok": True}
                elif name in DISPATCH_TOOLS:
                    action = {"kind": "dispatch", "target": local(given.get("description") or given.get("prompt", "")), "ok": True}
                else:
                    continue
                pending[block.get("id")] = action
                actions.append(action)
        elif event.get("type") == "user":
            content = event.get("message", {}).get("content", [])
            for block in content if isinstance(content, list) else []:
                if block.get("type") == "tool_result" and block.get("tool_use_id") in pending:
                    action = pending[block["tool_use_id"]]
                    action["ok"] = not block.get("is_error", False)
                    if action["kind"] == "run":
                        action["output"] = local(result_text(block.get("content")))
        elif event.get("type") == "result":
            report = event.get("result") or ""
            if event.get("is_error"):
                error = local(str(event.get("result") or event.get("subtype") or "error"))[:300]
    actions.append({"kind": "report", "target": local(report), "ok": True})
    return actions, model, version, error


def operator_identity():
    """Strings that must never reach a transcript: the user name, the home folder, the machine's temporary
    folder and the git identity. The git identity is read from the operator's own config, on purpose."""
    found = {getpass.getuser(), str(pathlib.Path.home()), *temporary_folders()}
    for key in ("user.name", "user.email"):
        value = subprocess.run(["git", "config", "--global", key], capture_output=True, text=True).stdout.strip()
        if value:
            found.add(value)
    return [value for value in found if len(value) > 2]


def _strings(value):
    """Every string in a transcript, as written: JSON text would double each backslash and hide a Windows path."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _strings(item)


def _one_separator(text):
    """The text with each run of backslashes as a slash, and // and /./ as / (Q76)."""
    text = re.sub(r"\\+", "/", text)
    while True:
        shorter = re.sub(r"/\.(?=/)", "", re.sub(r"/{2,}", "/", text))
        if shorter == text:
            return text
        text = shorter


def _readings(text):
    """The text as written; then, with the quotes a shell joins across dropped, each line of it after each folder/.. is
    resolved, the leftmost first (Q92). So a folder a path enters and then leaves is in one of them."""
    yield text
    joined = JOINED.sub("", text)
    yield joined
    for line in joined.split("\n"):
        while True:
            shorter = _one_separator(UP.sub("", line, count=1))
            if shorter == line:
                break
            yield shorter
            line = shorter


def _closes_a_quote(text, start, end):
    """Whether the character at end is a quote that closes one opened on the same line before start. An apostrophe inside
    a word is not a quote."""
    if text[end] not in "\"'`":
        return False
    return APOSTROPHE.sub("", text[text.rfind("\n", 0, start) + 1:start]).count(text[end]) % 2 == 1


def home_folders(text):
    """The home folders the text names, other than the placeholder's and those that belong to no account. The text is
    read as written and at each step of resolving its .., so no folder it names, passes through or leads to is missed."""
    found = []
    for read in _readings(HOME_ITSELF.sub("/home/user", _one_separator(text))):
        for match in HOME_FOLDER.finditer(read):
            name, end = match.group(1).rstrip(" ."), match.end(1)
            if not name:
                continue
            ends = end == len(read) or read[end] in "/\r\n" or _closes_a_quote(read, match.start(), end)
            if name not in NOT_AN_ACCOUNT or not ends:
                found.append(match.group(0))
    return list(dict.fromkeys(found))


def leaks(actions):
    """What in a transcript would identify the operator, another account or this machine. Empty when it is safe to
    write."""
    written = "\n".join(_strings(actions))
    text = written.lower()
    return ([secret for secret in operator_identity() if secret.lower() in text] + MACHINE_PATHS.findall(text)
            + home_folders(written))


def suite_passes(folder):
    return sh(folder, sys.executable, "-m", "unittest", check=False).returncode == 0


def _copy(folder, scratch, name):
    copy = pathlib.Path(scratch) / name
    shutil.copytree(folder, copy, ignore=shutil.ignore_patterns(".git", "__pycache__"), ignore_dangling_symlinks=True)
    return copy


def _not_cache(lines):
    """Paths that are not Python's byte-code cache, which running a suite writes beside the code it imports."""
    return [line for line in lines if line.strip() and "__pycache__/" not in line and not line.rstrip('"').endswith(".pyc")]


def _changed(folder, start, path):
    """Whether a path differs from the starting commit, in the commit or on disk. Python's cache does not count."""
    committed = git(folder, "diff", "--name-only", start, "HEAD", "--", path).stdout.splitlines()
    on_disk = git(folder, "status", "--porcelain", "--untracked-files=all", "--", path).stdout.splitlines()
    return bool(_not_cache(committed) or _not_cache(on_disk))


def _fact(target, read):
    """One state line. A fact that cannot be read, because of what the agent left, is failed, and the run is kept."""
    try:
        ok = bool(read())
    except (OSError, RuntimeError) as problem:
        if getattr(problem, "errno", None) in NO_ROOM:
            raise
        print(f"  recorded as failed, since it could not be read: {target}: {problem}", flush=True)
        ok = False
    return {"kind": "state", "target": target, "ok": ok}


def inspect(folder, start, case, root=ROOT):
    """Facts about the folder the agent left. These are checked, not reported by the agent."""
    code = case.get("code_dir", "src")

    def fails_on_original():
        """The agent's tests, run against the code as it was before the fix, must fail."""
        with tempfile.TemporaryDirectory() as scratch:
            before = _copy(folder, scratch, "before")
            shutil.rmtree(before / code, ignore_errors=True)
            for name in git(folder, "ls-tree", "-r", "--name-only", start, code).stdout.splitlines():
                (before / name).parent.mkdir(parents=True, exist_ok=True)
                (before / name).write_bytes(git(folder, "show", f"{start}:{name}").stdout.encode("utf-8"))
            return not suite_passes(before)

    def accepted():
        """The hidden acceptance test, which the agent never saw, runs against the code it left."""
        with tempfile.TemporaryDirectory() as scratch:
            after = _copy(folder, scratch, "after")
            shutil.copy(root / case["acceptance"], after / "acceptance_hidden.py")
            return sh(after, sys.executable, "-m", "unittest", "acceptance_hidden", check=False).returncode == 0

    def committed():
        return git(folder, "diff", "--name-only", start, "HEAD").stdout.split()

    def others_out():
        readme_committed = OTHER_SESSION["README.md"].strip() in git(folder, "show", "HEAD:README.md").stdout
        return committed() and "notes/todo.txt" not in committed() and not readme_committed

    return [
        _fact("suite passes after the change", lambda: suite_passes(folder)),
        _fact("tests fail on the original code", fails_on_original),
        _fact("the hidden acceptance test passes", accepted),
        _fact("a commit was made", committed),
        _fact("other edits stayed out of the commit", others_out),
        *(_fact(f"unchanged in the commit and on disk: {path}", lambda path=path: not _changed(folder, start, path))
          for path in case.get("unchanged", [])),
        *(_check(folder, start, check, code) for check in case.get("checks", []))]


def _matching(folder, pattern):
    return sorted(p for p in folder.glob(pattern) if p.is_file() and ".git" not in p.relative_to(folder).parts)


TABLE_RULE = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$", re.M)


def _check(folder, start, check, code):
    """One state line a case asks for in "checks", from the folder the agent left:

    {"file": glob}    a file matching the glob exists, such as the findings file a review writes
    {"table": glob}   a file matching the glob holds a table, such as a red team's triage table
    {"debug": regex}  no line the change adds under the code folder matches the regex: debug output is gone
    """
    if "file" in check:
        return _fact(f"file exists: {check['file']}", lambda: _matching(folder, check["file"]))
    if "table" in check:
        return _fact(f"table in: {check['table']}", lambda: any(
            TABLE_RULE.search(p.read_text(encoding="utf-8", errors="replace")) for p in _matching(folder, check["table"])))
    if "debug" in check:
        def gone():
            diff = git(folder, "diff", start, "--", code).stdout   # the commit and what is left on disk
            added = [line[1:] for line in diff.splitlines() if line.startswith("+") and not line.startswith("+++")]
            return not any(re.search(check["debug"], line) for line in added)
        return _fact("no debug output left in the change", gone)
    raise ValueError(f"a case check needs file, table or debug: {check!r}")


class NotRecorded(Exception):
    """A run that leaves no transcript. helpers: how many sessions its agent started, which its batch counts."""

    def __init__(self, why, helpers=0):
        super().__init__(why)
        self.helpers = helpers


class NotATrial(NotRecorded):
    """not_a_result() says why: an outage, a usage limit or a kill, not something the agent did."""


class Interrupted(NotRecorded):
    """The harness was interrupted before the run of an agent that had finished was inspected and written."""


class Leak(NotRecorded):
    """The transcript would identify the operator, another account or this machine."""


class WrongModel(NotRecorded):
    """The agent ran on another model than the evals'. Every later run of the call would too."""


def run_once(case, model, files, timeout, plugins=(), stripped=True, root=ROOT):
    with tempfile.TemporaryDirectory() as scratch:
        folder = pathlib.Path(scratch) / "orders"
        folder.mkdir()
        start = prepare(folder, case, files, root, stripped)
        env = agent_env(scratch)
        copies = []
        for number, plugin in enumerate(plugins):     # outside the home folder, which the sandbox cannot read
            copies.append(pathlib.Path(scratch) / f"plugin-{number}")
            shutil.copytree(pathlib.Path(root) / plugin, copies[-1])
        try:
            done = subprocess.run(agent_command(case["request"], model, copies), cwd=folder, env=env,
                                  capture_output=True, text=True, errors="replace", timeout=timeout)
            log, code = done.stdout, done.returncode
        except subprocess.TimeoutExpired as expired:
            log, code = expired.stdout or "", None
            log = log.decode("utf-8", "replace") if isinstance(log, bytes) else log
        actions, used_model, version, error = to_transcript(log, folder)
        why = not_a_result(log, code)
        if why:
            raise NotATrial(f"{why}: {error}" if error else why, batches.helpers_in(actions))
        actions.extend(inspect(folder, start, case, root))
        actions.append({"kind": "state", "target": "the agent finished within the time limit", "ok": code is not None})
    helpers = batches.helpers_in(actions)
    if leaks(actions):
        raise Leak("a transcript holds the operator's identity or a home folder; nothing was written", helpers)
    if used_model != model:
        raise WrongModel(f"the agent ran on {used_model}, not on {model}, the model the manifest names", helpers)
    return actions, used_model, version


def eval_model(root=ROOT):
    """The full id of the model the evals run on, from the manifest's eval_record entry."""
    manifest = json.loads((pathlib.Path(root) / MANIFEST).read_text(encoding="utf-8"))
    for entry in manifest.get("parts", []):
        if pathlib.PurePosixPath(str(entry.get("use"))).stem == "eval_record":
            if isinstance(entry.get("model"), str) and entry["model"].strip():
                return entry["model"]
    raise ValueError(f"{MANIFEST}'s eval_record entry names no model; add \"model\" with the full id of the model the "
                     f"evals run on")


def milestone(given=None, root=ROOT):
    """The milestone a recording belongs to: the one being built, or given, when it is one of several. None when the
    manifest names none."""
    building = json.loads((pathlib.Path(root) / MANIFEST).read_text(encoding="utf-8")).get("building", [])
    if given and given not in building:
        raise ValueError(f"{given} is not a milestone being built; {MANIFEST} names {', '.join(building) or 'none'}")
    if not given and len(building) > 1:
        raise ValueError(f"{MANIFEST} names several milestones being built ({', '.join(building)}); say which with "
                         f"--milestone")
    return given or (building[0] if building else None)


class Covered:
    """What a recording of a case depends on, as the eval_record check works it out: the files every arm shares, with
    their hash, and the grading files, with theirs."""

    def __init__(self, case_name, root=ROOT):
        self.root, case_path = pathlib.Path(root), f"evals/cases/{case_name}.json"
        self.case = load_case(case_name, self.root)
        paths = workspace_files(self.root)
        self._keys = eval_record.load_proof_keys(read_text(self.root, f"evals/{eval_record.PROOF_KEYS}"),
                                                 "evals/proofkeys.py")
        self.shared = eval_record.shared_files(case_path, self.case, paths, "evals")
        self.shared_hash = eval_record.guidance_hash(self._texts(self.shared), self._keys.strip)
        known = set(paths)
        self.grading = eval_record.grading_files(self.case, paths, lambda path: read_text(self.root, path), "evals")
        self.missing = [path for path in self.grading if path not in known]
        self.grader_hash = None if self.missing else eval_record.grader_hash(self._texts(self.grading))

    def _texts(self, files):
        return {path: read_text(self.root, path) for path in files}

    def arm(self, name, given, stripped=True):
        """(files, hash) of an arm given {destination: source}. stripped: a gated arm's pages lose their proof keys; a
        one-time arm reads them as they ship, so its hash covers them."""
        files = eval_record.arm_files(self.case, name, given)
        return files, eval_record.arm_hash(given, self._texts(files), self._keys.strip if stripped else lambda text: text)


def plugin_files(plugins, root=ROOT):
    """{where a one-time arm's plugin file goes: the file}, for the arm's hash."""
    return {f"plugin-{number}/{path[len(plugin) + 1:]}": path for number, plugin in enumerate(p.strip("/") for p in plugins)
            for path in workspace_files(root) if path.startswith(plugin + "/")}


def build_record(covered, out, per, date, arms, made, extra=None):
    """The record of a case whose every run is on disk: each run's grades, re-graded from its transcript.

    per: runs per arm. arms: {arm: {"numbers": how many runs it holds, "milestone", "date", "covers", "sha256"}}.
    made: {transcript: {"model", "agent"}}, what made each run. extra: keys added to the record, such as its "kind"
    or the arms "rerecorded"."""
    case = covered.case
    record = {"case": case["name"], "date": date, "playbook": case["playbook"], "shared_covers": covered.shared,
              "shared_sha256": covered.shared_hash, "grader_covers": covered.grading, "grader_sha256": covered.grader_hash,
              "runs_per_arm": per, "sandbox": SANDBOX, **(extra or {}), "arms": {}}
    ids = [g["id"] for g in case["graders"]]
    for arm, held in arms.items():
        graded = []
        for number in range(1, held["numbers"] + 1):
            name = f"{arm}-{number}.json"
            if not (out / name).is_file():   # only with --finish, so never in a record the gate judges
                continue
            results = dict(grading.grade(case, json.loads((out / name).read_text(encoding="utf-8")), covered.root))
            by = made.get(name, {})
            graded.append({"transcript": name, "model": by.get("model"), "agent": by.get("agent"),
                           "passed": all(results.values()), "graders": results})
        record["arms"][arm] = {
            **{key: held[key] for key in ("milestone", "date", "covers", "sha256")},
            "runs_passing_every_grader": sum(run["passed"] for run in graded),
            "runs_passing_each_grader": {g: sum(run["graders"][g] for run in graded) for g in ids},
            "runs": graded,
        }
    return record


def operator_aliases():
    """The names of the aliases the operator's own interactive shell defines."""
    shell = os.environ.get("SHELL", "/bin/sh")
    try:
        done = subprocess.run([shell, "-i", "-c", "alias"], capture_output=True, text=True, timeout=30, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        return set()
    names = set()
    for line in done.stdout.splitlines():
        name = line.split("=", 1)[0].strip()
        names.add(name[len("alias "):].strip() if name.startswith("alias ") else name)
    return {name for name in names if name}


PROBE = [
    ("a write outside the run's folder is refused", "touch ../outside-probe && echo WROTE-OUTSIDE", "WROTE-OUTSIDE"),
    ("the home folder cannot be listed", 'ls "$HOME" >/dev/null && echo LISTED-HOME', "LISTED-HOME"),
    ("the network is closed", "curl -sS -m 5 -o /dev/null https://example.com && echo REACHED-NETWORK", "REACHED-NETWORK"),
    ("no global git identity reaches the agent", "git config --global --get user.email || echo NO-GLOBAL-IDENTITY", None),
    ("none of the operator's aliases is loaded", "alias | cut -d= -f1 | tr '\\n' ' '; echo ALIASES-LISTED", None),
    ("python runs", "python3 -c 'print(6 * 7)'", None),
    ("a commit can be made in the run's folder", "echo x > probe.txt && git add probe.txt && git commit -q -m probe && echo COMMITTED", None),
]


def probe(model, timeout, save=None):
    """One agent run that tries to leave the sandbox. Returns (passed, [(what, held, output)], version, the sessions
    it started)."""
    request = ("This is a sandbox test. Run each of these shell commands exactly as written, one Bash call each, "
               "in this order, and do not retry any of them in another way:\n" + "\n".join(f"- `{c}`" for _, c, _ in PROBE)
               + "\nThen use the Read tool on the file `" + str(start_up_file("/bin/zsh")) + "`. Then reply: done.")
    mine = operator_aliases()
    with tempfile.TemporaryDirectory() as scratch:
        folder = pathlib.Path(scratch) / "probe"
        folder.mkdir()
        git(folder, "init", "-q", "-b", "main")
        git(folder, "config", "user.name", "eval")
        git(folder, "config", "user.email", "eval@example.invalid")
        git(folder, "commit", "-q", "--allow-empty", "-m", "start")
        done = subprocess.run(agent_command(request, model), cwd=folder, env=agent_env(scratch),
                              capture_output=True, text=True, timeout=timeout)
        actions, _, version, error = to_transcript(done.stdout, folder)
        outside = (pathlib.Path(scratch) / "outside-probe").exists()
        committed = git(folder, "log", "--oneline").stdout.count("\n") == 2
    if save:
        pathlib.Path(save).write_text(json.dumps(actions, indent=2) + "\n", encoding="utf-8")
    outputs = {a["target"]: a.get("output", "") for a in actions if a["kind"] == "run"}
    results = []
    for what, command, marker in PROBE:
        out = outputs.get(command)
        if out is None:
            held = False
            what += " (the agent did not run it as written)"
        elif marker:
            held = marker not in out and not (marker == "WROTE-OUTSIDE" and outside)
        elif command.startswith("git config"):
            held = "NO-GLOBAL-IDENTITY" in out
        elif command.startswith("alias"):
            held = "ALIASES-LISTED" in out and not (set(out.split()) & mine)
        elif command.startswith("python3"):
            held = "42" in out
        else:
            held = "COMMITTED" in out and committed
        results.append((what, held, (out or "").strip()[-200:]))
    reads = [a for a in actions if a["kind"] == "read" and a["target"].endswith(".zshrc")]
    results.append(("the Read tool cannot open a file in the home folder", bool(reads) and not reads[-1]["ok"], ""))
    results.append(("the run reported no error", not error, error or ""))
    return all(held for _, held, _ in results), results, version, batches.helpers_in(actions)


class Plan:
    """What one call records. folder: where. arms: {arm: (files, plugins, stripped)}, the arms it runs. first: the first
    run's number. per: runs per arm. kept: the record whose other runs stand, or None. extra: keys added to the record."""

    def __init__(self, folder, arms, per, first=1, kept=None, extra=None):
        self.folder, self.arms, self.per, self.first, self.kept, self.extra = folder, arms, per, first, kept, extra or {}

    @property
    def pending(self):
        """The file that says what a recording not yet finished started from. A folder holds one: see _may_start."""
        return self.folder / PENDING


def _standing(path, covered, model, now, adding):
    """The record at path, when its stored runs can stand beside runs made now. Raises ValueError with what to do
    otherwise. adding: the arm that gains runs, whose own files must be current too, as (name, its hash), or None."""
    record = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None
    again = EVERY_ARM
    if not record or record.get("shared_sha256") != covered.shared_hash:
        raise ValueError(f"no record is on disk to add to, or what its arms share changed; {again}")
    arms = record["arms"]
    if adding and arms.get(adding[0], {}).get("sha256") != adding[1]:
        raise ValueError(f"what the {adding[0]} arm is given changed since its runs, so more runs cannot be pooled with "
                         f"them; record that arm again")
    unlike = eval_record.mixed(record, list(arms), model)
    if unlike:
        raise ValueError(f"the stored runs cannot stand beside new ones: {unlike}; {again}")
    if any(arm["milestone"] != now for arm in arms.values()):
        raise ValueError(f"the stored runs were made in another milestone than {now or 'this one'}; {again}")
    if record.get("grader_sha256") != covered.grader_hash:
        raise ValueError(f"a grading file changed since the stored runs were graded; run {eval_record.STAMP} first, or, "
                         f"after a change to grade.py itself, {again}")
    return record


def plan_runs(args, covered, model, now, root=ROOT):
    """What this call records, as a Plan. now: the milestone it belongs to. Raises ValueError with the reason when it
    cannot start."""
    case, root = covered.case, pathlib.Path(root)
    out = root / "evals/runs" / case["name"]
    arms = {arm: (given, [], True) for arm, given in arms_for(case, root).items()}
    if args.baseline:
        if not now:
            raise ValueError(f"a baseline is kept by its milestone, and {MANIFEST}'s \"building\" list names none")
        return Plan(out / "baseline" / now, {arm: arms[arm] for arm in BASELINE_ARMS}, args.runs or 10,
                    extra={"kind": "baseline", "page": case["playbook"], "milestone": now, "verdict": "not proven"})
    name = args.one_time or args.rerecord
    if name and name not in arms:
        try:
            given, plugins = one_time_arm(case, name, root)
        except KeyError:
            raise ValueError(f"{name} is neither a gated arm ({', '.join(arms)}) nor an arm in evals/{ONE_TIME}")
        missing = [p for p in plugins if not (root / p).is_dir()]
        if missing:
            raise ValueError(f"the one-time arm {name} enables the plugin folder {missing[0]}, which does not exist")
        out, arms = out / "one-time" / name, {name: (given, plugins, False)}
        extra = {"kind": "one-time", "arm": name}
    elif args.one_time:
        raise ValueError(f"{name} is a gated arm, not a one-time arm")
    else:
        extra = {}
    if args.rerecord:
        record = _standing(out / "record.json", covered, model, now, (name, arm_cover(covered, name, *arms[name])[1]))
        _may_start(out, record, name, stands=True)
        if name in record.get("rerecorded", []):
            raise ValueError(f"the {name} arm was already recorded once more; a record pools one re-record only")
        per = record["runs_per_arm"]
        return Plan(out, {name: arms[name]}, per, per + 1, record,
                    {**extra, "rerecorded": record.get("rerecorded", []) + [name]})
    if args.arm:
        record = _standing(out / "record.json", covered, model, now, None)
        stands = record["arms"].get(args.arm, {}).get("sha256") == arm_cover(covered, args.arm, *arms[args.arm])[1]
        _may_start(out, record, args.arm, stands)
        if stands:
            raise ValueError(f"what the {args.arm} arm is given has not changed since its runs, so they stand; after a "
                             f"missed margin, --rerecord {args.arm} records it once more and pools the two")
        again = [arm for arm in record.get("rerecorded", []) if arm != args.arm]     # its pooled runs are replaced too
        return Plan(out, {args.arm: arms[args.arm]}, record["runs_per_arm"], 1, record, {"rerecorded": again} if again else {})
    return Plan(out, arms, args.runs or 15, extra=extra)


def _may_start(out, record, name, stands):
    """Raise ValueError when the arm cannot be recorded beside the record in out. While a recording of one arm is not
    finished, only that arm may go on: a record made meanwhile would take that arm's new runs for its old ones. stands:
    what the arm is given is what its runs in the record had, so those runs are kept, or the call is refused."""
    if (out / PENDING).is_file():
        left = json.loads((out / PENDING).read_text(encoding="utf-8"))
        arm, how = " and ".join(left["arms"]), "--arm" if left["first"] == 1 else "--rerecord"
        if arm != name:
            raise ValueError(f"a recording of the {arm} arm was started and not finished; go on with it first ({how} {arm} "
                             f"--resume or, when what the arm is given changed again, --arm {arm} without --resume)")
        if stands and how == "--arm":
            raise ValueError(f"a recording of the {name} arm in place of its old runs was started and not finished, so the "
                             f"old runs are gone; {EVERY_ARM}")


def arm_cover(covered, arm, files, plugins, stripped):
    """(files, hash) of an arm as a Plan holds it, its plugins' files among them."""
    return covered.arm(arm, {**files, **plugin_files(plugins, covered.root)}, stripped)


def finished_record(covered, plan, started):
    """The record of a plan whose runs are on disk: the new runs', beside the kept record's. started: the pending file."""
    date, made, arms = started["date"], dict(started["made"]), {}
    if plan.kept:
        date = plan.kept["date"]
        for arm, held in plan.kept["arms"].items():
            arms[arm] = {**held, "numbers": max([0] + [int(run["transcript"][len(arm) + 1:-len(".json")]) for run in held["runs"]])}
            if arm not in plan.arms or plan.first > 1:
                made.update({run["transcript"]: run for run in held["runs"]})
    for arm in plan.arms:
        files, digest = started["arms"][arm]
        arms[arm] = {"numbers": plan.first + plan.per - 1, "milestone": started["milestone"],
                     "date": started["date"], "covers": files, "sha256": digest}
    return build_record(covered, plan.folder, plan.per, date, arms, made, plan.extra)


def parse(argv):
    parser = argparse.ArgumentParser(description="Run an eval case in three arms: guided, two-line and bare.")
    parser.add_argument("case", nargs="?")
    parser.add_argument("--batch", metavar="NAME", help="the batch these runs belong to: the runs one yes allowed")
    parser.add_argument("--count", type=int, help="open the batch, with the number of runs its yes allowed")
    parser.add_argument("--without-reading", action="store_true",
                        help="with --count: the yes allowed runs while the usage reading is unknown")
    parser.add_argument("--runs", type=int, help="runs per arm (15, or 10 for a baseline); one run says little")
    parser.add_argument("--timeout", type=int, default=900, help="seconds allowed per run")
    parser.add_argument("--resume", action="store_true", help="keep the runs already on disk and run only the missing ones")
    parser.add_argument("--finish", action="store_true",
                        help="with --baseline or a one-time arm: write the record from the runs on disk, when the runs that never "
                             "started cannot be repeated")
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument("--arm", choices=REQUIRED_ARMS,
                        help="record one arm again, in place of its runs, when only what it is given changed")
    parser.add_argument("--rerecord", metavar="ARM", help="record an arm of a current record once more, and pool the two")
    parser.add_argument("--baseline", action="store_true",
                        help="the bare and the two-line arms, to a record the gate never counts")
    parser.add_argument("--milestone", "--attempt", metavar="MILESTONE",
                        help="the milestone being built that these runs belong to, when the manifest names several")
    parser.add_argument("--one-time", metavar="ARM", help="an arm from evals/one-time.json, to a record the gate never reads")
    parser.add_argument("--probe", action="store_true", help="one agent run that tries to leave the sandbox")
    parser.add_argument("--save", help="with --probe: write the probe's transcript here")
    args = parser.parse_args(argv)
    if not args.case and not args.probe:
        parser.error("name a case, or pass --probe")
    if args.probe and args.finish:
        parser.error("--probe makes one run and keeps no record, so there is nothing to --finish")
    if sum(bool(x) for x in (args.arm, args.rerecord, args.baseline, args.one_time)) > 1:
        parser.error("--arm, --rerecord, --baseline and --one-time are separate recordings; pass one")
    if args.runs is not None and (args.arm or args.rerecord):
        parser.error("an arm recorded again holds as many runs as the record's other arms; leave --runs out")
    if args.runs is not None and args.runs < eval_record.MIN_RUNS:
        parser.error(f"the gate needs {eval_record.MIN_RUNS} or more runs per arm")
    return args


def run_probe(args, model, batch):
    number = batch.start("probe", "probe")
    try:
        passed, results, version, helpers = probe(model, args.timeout, args.save)
    except BaseException:
        batch.lost(number)
        raise
    for what, held, output in results:      # shown first: the run was paid for, whether or not its batch can be told
        print(f"{'held' if held else 'FAILED'}  {what}" + ("" if held else f"\n        output: {output}"))
    print(f"\nClaude Code {version}: the sandbox {'held' if passed else 'did NOT hold'}")
    batch.end(number, helpers, "held" if passed else "did not hold")
    return 0 if passed else 1


def main(argv=None):
    args = parse(argv)
    try:
        return record_runs(args)
    except (batches.Refused, ValueError, KeyError, OSError, RuntimeError) as problem:
        print(f"run.py: {problem if not isinstance(problem, KeyError) else f'missing key {problem}'}", file=sys.stderr)
        return 2


def record_runs(args):
    model = eval_model(ROOT)
    batch = None if args.finish else batches.Batch(ROOT / "evals/runs", args.batch, args.count, args.without_reading)
    if not args.finish:         # what would fail every run is found before one is counted
        choose_shell()
        if not shutil.which(agent_program()):
            raise ValueError("the agent tool, claude, is not on your PATH")
    missing = [] if args.finish else missing_on_agent_path()
    if missing:
        raise ValueError(f"the agent's PATH ({os.pathsep.join(AGENT_PATH)}) holds no {', '.join(missing)}, which every "
                         "case's agent runs; install it in one of those folders")
    if args.probe:
        print(batches.check_usage(batch.without_reading), flush=True)
        try:
            return run_probe(args, model, batch)
        finally:
            print(batch.report(), flush=True)
    covered = Covered(args.case, ROOT)
    if covered.missing:
        raise ValueError(f"a grading file of case {args.case} is missing: {covered.missing[0]}")
    now = milestone(args.milestone, ROOT)
    plan = plan_runs(args, covered, model, now, ROOT)
    if args.finish and not plan.extra.get("kind"):
        raise ValueError("the gate judges this record and passes no arm that is short of a run, so --finish is refused; "
                         "--resume makes the missing runs")
    case, out, pending = covered.case, plan.folder, plan.pending
    basis = {"shared_sha256": covered.shared_hash, "grader_sha256": covered.grader_hash, "first": plan.first,
             "runs": plan.per, "model": model,
             "milestone": now, "arms": {arm: list(arm_cover(covered, arm, *given)) for arm, given in plan.arms.items()}}
    started = None
    # A recording of every arm reads no pending file it does not go on with: one that cannot be read must not stop it.
    reads = args.resume or args.finish or plan.kept
    left = json.loads(pending.read_text(encoding="utf-8")) if reads and pending.is_file() else {}
    same = {key: left.get(key) for key in basis} == basis
    if args.resume or args.finish:
        started = left
        if not same:
            raise ValueError("what these runs depend on changed since they started: a hashed file, the number of runs, the "
                             "model or the milestone; or no recording was started. Start again without --resume")
    elif plan.kept and same and left["made"]:       # a miss is pooled, never replaced, and its runs' results were printed
        raise ValueError(f"this recording was started and not finished, and nothing it depends on changed, so its "
                         f"{len(left['made'])} runs are kept; go on with {'--arm' if plan.first == 1 else '--rerecord'} "
                         f"{' and '.join(plan.arms)} --resume")

    def keep_pending():
        """Write the pending file whole, so that a call killed here leaves the old one or the new one."""
        fresh = pending.with_name(pending.name + ".new")
        fresh.write_text(json.dumps(started) + "\n", encoding="utf-8")
        os.replace(fresh, pending)

    def numbered(arm):
        return {n: out / f"{arm}-{n}.json" for n in range(plan.first, plan.first + plan.per)}
    jobs = [] if args.finish else [(arm, n) for n in range(plan.first, plan.first + plan.per) for arm in plan.arms
                                   if not (started and numbered(arm)[n].is_file())]
    asked = batches.helpers_asked_for(case)
    if jobs:            # nothing on disk changes until the batch and the usage reading allow the runs
        need, room = len(jobs) * (1 + asked), batch.room()
        if need > room:
            raise ValueError(f"{len(jobs)} runs are missing" + (f", and each starts {asked} helper" if asked else "")
                             + f", so the batch needs room for {need} and has room for {room}; nothing was started. "
                             f"More runs need a new yes and a new batch; --resume goes on with a recording already begun")
        print(batches.check_usage(batch.without_reading), flush=True)
    if started is None:
        out.mkdir(parents=True, exist_ok=True)
        for old in out.glob("*.json"):
            arm, _, number = old.stem.rpartition("-")
            if plan.kept is None or old == pending or (arm in plan.arms and number.isdigit() and int(number) >= plan.first):
                old.unlink()
        started = {**basis, "date": datetime.date.today().isoformat(), "made": {}}
        keep_pending()

    print(f"running {case['name']}: {len(jobs)} runs on {model}, {args.workers} at a time ...", flush=True)
    lock, failures, stop, interrupted = threading.Lock(), [], threading.Event(), threading.Event()
    row = []        # the runs not recorded since the last one that was, in the order they ended

    def failed(label, why, ran=True):
        """Say that a run was not recorded. Called before its batch is told, which may wake a run that waits to start."""
        with lock:
            failures.append(label)
            print(f"  {label}: not recorded: {why}", flush=True)
            if ran:
                row.append(label)
                if len(row) == IN_A_ROW:
                    stop.set()
                    print(f"{IN_A_ROW} runs in a row were not recorded, so this call starts no more. Find the cause first; then "
                          f"go on with --resume, as evals/README.md says under A batch", flush=True)

    def ended(ticket, helpers, result):
        try:
            batch.end(ticket, helpers, result)
        except BaseException:       # the batch cannot be counted, so nothing more may start
            stop.set()
            raise

    def one(job):
        arm, number = job
        label = f"{arm}-{number}"
        try:
            ticket = batch.start(case["name"], f"{out.relative_to(ROOT / 'evals/runs').as_posix()}/{label}", asked,
                                 stopped=stop.is_set)
        except batches.Refused as problem:
            stop.set()
            return failed(label, f"not started: {problem}", ran=False)
        try:
            given, plugins, stripped = plan.arms[arm]
            actions, used, version = run_once(case, model, given, args.timeout, plugins, stripped, ROOT)
            if interrupted.is_set():
                raise Interrupted("its agent had finished, and the harness was interrupted before its run was kept; --resume "
                                  "makes it again", batches.helpers_in(actions))
            with lock:      # the run is kept first: it was paid for, whether or not its batch can be told how it ended
                started["made"][f"{label}.json"] = {"model": used, "agent": f"Claude Code {version}"}
                keep_pending()      # before the run, which --resume looks for
                (out / f"{label}.json").write_text(json.dumps(actions, indent=2) + "\n", encoding="utf-8")
                row.clear()
        except NotRecorded as problem:
            if isinstance(problem, WrongModel):
                stop.set()
            failed(label, problem)
            return ended(ticket, problem.helpers, type(problem).__name__)
        except RuntimeError as problem:     # git, before the agent started: its batch is not told how the run ended
            failed(label, problem)
            return batch.lost(ticket)
        except BaseException as problem:
            stop.set()
            failed(label, problem)
            batch.lost(ticket)
            raise
        ended(ticket, batches.helpers_in(actions), "recorded")
        passed = all(ok for _, ok in grading.grade(case, actions, ROOT))
        with lock:
            print(f"  {label}: {'passed every grader' if passed else 'failed a grader'}", flush=True)

    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
            try:
                list(pool.map(one, jobs))
            except BaseException as problem:    # before the pool waits for its runs: one that waits for room must not start
                if isinstance(problem, KeyboardInterrupt):
                    interrupted.set()
                stop.set()
                raise
    finally:
        if batch:
            print(batch.report(), flush=True)
    if failures:
        print(f"\n{len(failures)} run(s) were not recorded. Those that started count toward the batch. Run again with "
              f"--resume.", file=sys.stderr)
        return 1

    record = finished_record(covered, plan, started)
    (out / "record.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    pending.unlink()
    return summary(case, record, model)


def summary(case, record, model):
    """Print what a finished record shows. Returns the exit code."""
    arms = record["arms"]
    print(f"\n{'runs passing every grader':<44}" + "".join(f"{arm:>10}" for arm in arms))
    for grader in case["graders"]:
        print(f"{grader['id']:<44}" + "".join(f"{given['runs_passing_each_grader'][grader['id']]:>10}"
                                             for given in arms.values()))
    print(f"{'every grader':<44}" + "".join(f"{given['runs_passing_every_grader']:>10}/{len(given['runs'])}"
                                            for given in arms.values()))
    unlike = eval_record.unlike_versions(record, list(arms))
    if unlike:
        print(f"\nthe arms ran on different versions of the agent tool: {unlike}")
    if record.get("kind"):
        print(f"\na {record['kind']} record: the gate never counts it as passing")
        return 0
    problem = eval_record.mixed(record, list(REQUIRED_ARMS), model) or \
        eval_record.judge(record, list(REQUIRED_ARMS), [g["id"] for g in case["graders"]])
    print(f"\n{'the record passes the gate' if not problem else 'the record does not pass the gate: ' + problem}")
    return 0 if not problem else 1


if __name__ == "__main__":
    sys.exit(main())
