"""Hook: the review gate, before a shell command. M4 slices L2 and L3.

A pull request in this repository opens only as a draft, and only when a review is shown to have run on what it
changes; it is published with `python3 ws.py ready NUMBER` and merged with `python3 ws.py merge NUMBER`, which run
the same gate from the base commit's engine (wslib/mark.py). Before a shell command, this hook refuses:

- `gh pr create` without `--draft`, in any repository, and a `gh api` POST to a repository's pulls without
  `draft=true`;
- either one, in this repository, when the pushed branch's range from its merge base with main changes a machinery
  path or code under src/ and the pushed tip does not read `reviewed` (the engine's `review` fact). A range of
  guidance pages alone needs no mark: the instruction review's trailers hold it. A branch that is not pushed, or a
  pull request it cannot place, is refused, since its tip is unknown. A pull request in a pinned repository or any
  other needs no mark: an agent opens a draft there and a person does the rest;
- an agent's `gh pr ready` and `gh pr merge`, in every repository, and a `gh api` call to a pull request's merge
  endpoint: here `ws.py ready` and `ws.py merge` do both, and elsewhere a person does;
- a write to the review's evidence: the dispatch records and each branch's `cap.json`, the completion records, the
  findings records and the mark's store under docs/records/reviews/, and each agent tool's session transcript
  files that the adapter reads, Claude Code's `~/.claude/projects/*/*.jsonl` and Codex's
  `~/.codex/sessions/**/rollout-*.jsonl`, not their folders, so the memory files beside them stay writable. Any
  write the shared parser reports, a command that names one of them unless its program only reads, as the git
  folder's readers' rule says (wslib/gitrules.py), and a git command that writes the working tree there, such as
  `git rm`, `git mv`, `git checkout` or `git restore` of a path. Only `ws.py dispatch`, `ws.py review collect` and
  `ws.py review mark` write the records, and the agent tool itself writes its transcripts;
- `claude` with `--resume`, `-r`, `--continue`, `-c`, `--from-pr` or `--session-id`, and `codex` with a `resume`
  word, so a dispatched reviewer stays one turn (L2). It refuses them for any session: a dispatch record sits
  uncommitted in the working copy that ran the dispatch, which another working copy cannot read, and `--continue`
  and `--last` name no session at all. A person's own terminal runs no hook;
- any command the one rule leaves unresolved (decision 0022), since it may spell one of the above.

It reads the command line with the shared parser, wslib/shell.py. It does not see a program started by another
name, an interpreter's or a script's own writes, or a person's hand edit, as the README's limits say.
"""
import posixpath
import re

from wslib import gitrules
from wslib import prcalls
from wslib import shell

KIND = "hook"
EVENT = "before-shell"
NEEDS = ("session", "git_config", "review")
PAGE = "docs/playbooks/review-orchestrator.md"
CLAUDE_LONG = ("--resume", "--continue", "--from-pr", "--session-id")
CLAUDE_SHORT = set("rc")
STORES = ("dispatches", "completions", "findings", "marks")
STORE = re.compile(r"(?:^|/)docs/records/reviews(?:/(?:" + "|".join(STORES) + r")(?:/|$)|/?$)")
TRANSCRIPT = re.compile(r"(?:^|/)\.claude/projects/[^/]+/[^/]+\.jsonl$|(?:^|/)\.codex/sessions/(?:.+/)?rollout-[^/]*"
                        r"\.jsonl$")
GIT_WRITERS = {"rm", "mv", "checkout", "restore", "clean", "apply", "am", "stash", "checkout-index", "update-index"}
MARK = "python3 ws.py review mark"
STARTERS = ("ws.py", "launch.sh", "start.py")
RUNNERS = re.compile(r"^(?:python[\d.]*|py|sh|bash|zsh|dash|ksh)$")
# The review's own commands, which name its records to read or carry them and write them only as the collector,
# the dispatch or the mark writes them (M4 slice L3, fix round 1).
OWN_COMMANDS = (("review", "collect"), ("review", "mark"), ("review", "status"), ("review", "gate"), ("dispatch",))


def evidence(path):
    """What a path is, when it is the review's evidence: a store under docs/records/reviews/, or a transcript."""
    folded = gitrules.fold(path or "")
    if STORE.search(folded):
        return "the review's records under docs/records/reviews/: the dispatch records and cap.json, the completion " \
               "and findings records and the mark's store"
    if TRANSCRIPT.search(folded):
        return "an agent tool's session transcript, which the review's collector reads"
    return None


def _claude(arguments):
    for argument in arguments:
        if argument == "--":
            return None
        if argument.startswith("--") and argument.split("=", 1)[0] in CLAUDE_LONG:
            return argument.split("=", 1)[0]
        if re.fullmatch(r"-[A-Za-z]+", argument) and CLAUDE_SHORT & set(argument[1:]):
            return argument
    return None


def _resumes(command):
    for arguments in shell.calls(command, "claude"):
        found = _claude(arguments)
        if found:
            return (f"claude {found} resumes or continues a session. An agent never resumes one from the shell: a "
                    f"dispatched reviewer given a second turn no longer counts, since its transcript no longer holds "
                    f"the prompt alone. Start a fresh session, or a review session with `python3 ws.py dispatch`. "
                    f"See {PAGE}")
    for arguments in shell.calls(command, "codex"):
        if "resume" in arguments:
            return (f"codex resume picks up an earlier session. An agent never resumes one from the shell: a "
                    f"dispatched reviewer given a second turn no longer counts, since its transcript no longer holds "
                    f"the prompt alone. Start a fresh session, or a review session with `python3 ws.py dispatch`. "
                    f"See {PAGE}")
    return None


def _name(word):
    return re.split(r"[\\/]", word or "")[-1].lower()


def _own_command(call):
    """True when the call runs one of the review's own ws.py commands, under any launcher spelling `person_only`
    reads: ws.py, wslib/launch.sh or wslib/start.py, as the program or as the script a Python or a shell runs."""
    words = [call.get("program") or ""] + list(call.get("args") or [])
    at = next((i for i, w in enumerate(words[:3]) if _name(w) in STARTERS), None)
    if at is None or (at and not RUNNERS.match(_name(words[0]))):
        return False
    rest = [w for w in words[at + 1:] if not w.startswith("-")]
    if _name(words[at]) == "start.py":
        rest = rest[1:]                                  # the workspace folder
    if rest and _name(rest[0]) == "ws.py":
        rest = rest[1:]
    return any(tuple(rest[:len(command)]) == command for command in OWN_COMMANDS)


def _placed(text, event, call):
    """The path as written, and the absolute path it names, folded, from the session's folder and the command's own
    folder after any cd, so a relative write after a cd is judged where it lands (fix round 1)."""
    home = None
    call_cwd = call.get("cwd")
    if text.startswith("~") or (call_cwd or "").startswith("~"):
        home = (event.get("git_config") or {}).get("home")
        if call_cwd and call_cwd.startswith("~/") and home:
            call_cwd = posixpath.join(home.replace("\\", "/"), call_cwd[2:])
    return [text, gitrules.place(text, event.get("cwd"), call_cwd, home) or ""]


def _writes_evidence(call, event):
    for write in call.get("writes") or ():
        for where in _placed(write.get("path") or "", event, call):
            what = evidence(where)
            if what:
                return (f"{write.get('path')} is {what}. Only ws.py dispatch, ws.py review collect and ws.py review "
                        f"mark write the records, and the agent tool its transcripts, so a review is judged on what "
                        f"its reviewers wrote. Write a finding's disposition with the edit tool. See {PAGE}")
    if not _own_command(call):
        for piece, _ in gitrules.named(call):
            for where in _placed(piece, event, call):
                what = evidence(where)
                if what:
                    return (f"{call.get('program')} names {piece}, {what}, and only a program that only reads, such "
                            f"as cat, grep or diff, or the review's own ws.py commands, may name it there. See {PAGE}")
    git = call.get("git") or {}
    if git.get("subcommand") in GIT_WRITERS:
        for word in git.get("args") or ():
            for where in _placed(word, event, call):
                what = evidence(where)
                if what:
                    return (f"git {git['subcommand']} {word} writes {what}, which only the review's commands write. "
                            f"Stage the records by name with git add, and leave them otherwise. See {PAGE}")
    return None


def _pull_request(call, found, event):
    kind = found["kind"]
    if kind == "ready":
        return ("gh pr ready publishes a pull request past the review gate. In this repository publish with "
                "`python3 ws.py ready NUMBER`, which runs the gate from the base commit's engine; in any other "
                f"repository a person publishes. See {PAGE}")
    if kind == "merge":
        return ("an agent merges no pull request through gh. In this repository merge with `python3 ws.py merge "
                "NUMBER`, which needs CI and the review gate to pass; in any other repository a person merges. See "
                "docs/changing-the-machinery.md")
    if found["unread"]:
        return f"this pull request cannot be judged: {found['unread']}. Write it with literal values. See {PAGE}"
    if not found["draft"]:
        return ("a pull request opens as a draft: add --draft (or the field draft=true). It is published with "
                f"`python3 ws.py ready NUMBER` once CI passes and its head passes the review gate. See {PAGE}")
    fact = (event.get("review") or {}).get(prcalls.key(call))
    if not isinstance(fact, dict):
        return f"where this pull request opens, and what it holds, was not worked out, so it cannot be judged. See {PAGE}"
    if fact.get("unresolved"):
        return f"this pull request cannot be judged: {fact['unresolved']}. See {PAGE}"
    if fact.get("repository") != "this" or not fact.get("needs") or fact.get("answer") == "reviewed":
        return None
    return (f"the branch {fact.get('head')} changes {fact['needs'][0]}, a machinery path or code under src/, and "
            f"its pushed tip {str(fact.get('pushed'))[:12]} reads {fact.get('answer')}: {fact.get('why')}. Review it "
            f"through the review orchestrator, {PAGE}: `python3 ws.py review round`, then `python3 ws.py review "
            f"collect`; commit and push the records, run `{MARK}`, and commit and push the mark. Then open the draft")


def decide(event, config):
    command = event.get("command") or ""
    why = shell.unresolved(command)       # the one rule (decision 0022)
    if why:
        return (f"this command cannot be judged: {why}, so it may open, publish or merge a pull request, or write "
                f"the review's records. Write it with literal words. See {PAGE}")
    resumed = _resumes(command)
    if resumed:
        return resumed
    for call in shell.analyze(command):
        refused = _writes_evidence(call, event)
        if refused:
            return refused
        found = prcalls.pull_request(call.get("gh")) if call.get("gh") else None
        if found:
            refused = _pull_request(call, found, event)
            if refused:
                return refused
    return None
