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
- an agent's `ws.py merge`, unless the merge policy, this entry's "merge_policy", names this repository's origin
  (the engine's `origin` fact) `agent`, the outward-write list names it (the `repositories` fact, as
  `outward_write` reads it), and the ws.py is the one at the top of a working copy of this repository; a command
  word ws.py's parser would read as merge but the hook cannot, as from a variable, is refused too (M4 slice L6,
  wslib/policy.py, decision 0023). A repository with no entry reads as `person`, where a person merges from a
  terminal, which runs no hook; `ws.py merge` refuses itself there too when it does not run at a terminal;
- a write to the review's evidence: the dispatch records and each branch's `cap.json`, the completion records, the
  findings records and the mark's store under docs/records/reviews/, and each agent tool's session transcript
  files that the adapter reads, Claude Code's `~/.claude/projects/*/*.jsonl` and Codex's
  `~/.codex/sessions/**/rollout-*.jsonl`, not their folders, so the memory files beside them stay writable. Any
  write the shared parser reports, a command that names one of them unless its program only reads, as the git
  folder's readers' rule says (wslib/gitrules.py), and a git command that writes the working tree there, such as
  `git rm`, `git mv`, `git checkout` or `git restore` of a path. Only `ws.py dispatch`, `ws.py review collect`,
  `ws.py review mark`, and a person's `ws.py review cap`, `ws.py review accept` and `ws.py teach-back` write the
  records, and the agent tool itself writes its transcripts;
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
from wslib import policy
from wslib import prcalls
from wslib import shell
from wslib import wscalls

KIND = "hook"
EVENT = "before-shell"
NEEDS = ("session", "git_config", "review", "worktrees", "repositories", "origin")
PAGE = "docs/playbooks/review-orchestrator.md"
POLICY_PAGE = "docs/decisions/0023-the-merge-policy.md"
CLAUDE_LONG = ("--resume", "--continue", "--from-pr", "--session-id")
CLAUDE_SHORT = set("rc")
STORES = ("dispatches", "completions", "findings", "marks")
STORE = re.compile(r"(?:^|/)docs/records/reviews(?:/(?:" + "|".join(STORES) + r")(?:/|$)|/?$)")
TRANSCRIPT = re.compile(r"(?:^|/)\.claude/projects/[^/]+/[^/]+\.jsonl$|(?:^|/)\.codex/sessions/(?:.+/)?rollout-[^/]*"
                        r"\.jsonl$")
GIT_WRITERS = {"rm", "mv", "checkout", "restore", "clean", "apply", "am", "stash", "checkout-index", "update-index"}
MARK = "python3 ws.py review mark"
# The review's own commands, which name its records to read or carry them and write them only as the collector,
# the dispatch or the mark writes them (M4 slice L3, fix round 1); and the defect register's cross-check, which reads a
# findings record (M4 slice L4).
OWN_COMMANDS = (("review", "round"), ("review", "collect"), ("review", "mark"), ("review", "status"), ("review", "gate"),
                ("dispatch",), ("defects", "check"))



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


def _home(event):
    return (event.get("git_config") or {}).get("home")


DRIVE = re.compile(r"^/([a-z])(?=/|$)")
WINDOWS = re.compile(r"^[a-z]:/")


def _windows(event):
    """True when the session runs on Windows, read from its resolved folder, which has a drive letter only there."""
    return bool(WINDOWS.match(gitrules.fold(str((event.get("worktrees") or {}).get("cwd") or event.get("cwd") or ""))))


def _norm(path, windows=False):
    """A path in one form for comparing: folded, forward slashes and no trailing slash; on Windows, Git Bash's /c/...
    is read as c:/..., so C:\\Users\\x, c:/users/x and /c/Users/x are one path, while on POSIX a folder /c stays
    /c (perf rounds 2 and 3)."""
    folded = gitrules.fold(path or "").rstrip("/")
    return DRIVE.sub(lambda m: f"{m.group(1)}:", folded, count=1) if folded and windows else folded


def _tops(event):
    """The top folder of every working copy of this repository, symbolic links resolved (the `worktrees` fact)."""
    fact = event.get("worktrees") or {}
    return {_norm(top, _windows(event)) for top in fact.get("tops") or ()}


def _cwd(event):
    """The session's folder with symbolic links resolved, so a path placed from it lands under a top of `_tops`."""
    return (event.get("worktrees") or {}).get("cwd") or event.get("cwd")


def _own_top(path, tops, windows=False):
    """True when the path is ws.py or a launcher at the top of one of this repository's working copies."""
    path = _norm(path, windows)
    return any(path in (f"{top}/ws.py", f"{top}/wslib/launch.sh", f"{top}/wslib/start.py") for top in tops)


def _ws(call):
    """(the call's words, its program first; the index of ws.py or its launcher; the index where ws.py's own
    arguments start; the indexes of the words computed when the command runs, as from a variable) when the call runs
    ws.py, read as `person_only` reads it (wslib/wscalls.py); else None."""
    words = [call.get("program") or ""] + list(call.get("args") or [])
    at = wscalls.starter(words)
    first = wscalls.ws_arguments(words, at) if at is not None else None
    if first is None:
        return None
    return words, at, first, {index + 1 for index in call.get("dynamic_args") or ()}


def _here(call, event, words, at):
    """True when the ws.py or the launcher at words[at] is at the top of a working copy of this repository. It is
    placed from the call's folder, or, when the parser could not follow a cd, from every folder `_bases` gives, and
    each must land on such a top; a ws.py or a launcher elsewhere, another repository's clone included, is not this
    one (fix rounds 2 and 3)."""
    tops = _tops(event)
    if not tops:
        return False
    bases = [call.get("cwd")] if call.get("cwd") is not None else (_bases(event, call) if
                                                                     call.get("cd_folders") else [None])
    for base in bases:
        placed = gitrules.place(words[at], _cwd(event), _folder(base, event) if base is not None else ".", _home(event))
        if not placed or not _own_top(placed, tops, _windows(event)):
            return False
    return True


ROOT_OPTION = "--root"      # ws.py's one option that takes a value, before its command


def _takes_value(word):
    """True for `--root` with its value in the next word, or a prefix argparse reads as it, `--r` and longer."""
    return "=" not in word and len(word) >= 3 and ROOT_OPTION.startswith(word)


def _command(words, first, computed=()):
    """ws.py's command words: its arguments that are not options, `--root VALUE` skipped, as argparse reads it even
    shortened. A word computed when the command runs is None, since it may be any word (M4 slice L6, review round
    1)."""
    rest, skip = [], False
    for index in range(first, len(words)):
        word = words[index]
        if skip:
            skip = False
        elif index in computed:
            rest.append(None)
        elif _takes_value(word):
            skip = True
        elif not word.startswith("-"):
            rest.append(word)
    return rest


def _own_command(call, event):
    """True when the call runs one of the review's own commands with ws.py, `wslib/launch.sh` or `wslib/start.py`
    at the top of a working copy of this repository."""
    found = _ws(call)
    if found is None or not _here(call, event, found[0], found[1]):
        return False
    rest = _command(found[0], found[2], found[3])
    return any(tuple(rest[:len(command)]) == command for command in OWN_COMMANDS)


def _merges(call, event, config):
    """Why an agent's `ws.py merge` is refused here, or None. It passes only when the merge policy names this
    repository's origin `agent`, the outward-write list names it, and the ws.py is this repository's. A command word
    computed when the command runs may be merge, so it is judged as one. A person's merge from a terminal runs no
    hook (M4 slice L6, wslib/policy.py)."""
    found = _ws(call)
    if found is None:
        return None
    words, at, first, computed = found
    command = _command(words, first, computed)[:1]
    if command not in (["merge"], [None]):
        return None
    what = "an agent's ws.py merge" if command == ["merge"] else \
        "an agent's ws.py command whose word is computed when it runs, and so may be merge,"
    if not _here(call, event, words, at):
        if not _tops(event):
            return (f"git could not list this repository's working copies, so the hook cannot tell whether {words[at]} "
                    f"is this repository's ws.py, and {what} is refused. Report it to the person. See "
                    f"{POLICY_PAGE} and {PAGE}")
        return (f"{words[at]} is not the ws.py of a working copy of this repository, so the merge policy of the "
                f"repository it merges in is not read here, and it reads as person: an agent opens drafts there and a "
                f"person merges, so {what} is refused. Report the pull request to the person. See "
                f"{POLICY_PAGE} and {PAGE}")
    who, why = policy.read(config.get("merge_policy", {}), event.get("origin"),
                           (event.get("repositories") or {}).get("repositories"))
    if who == policy.AGENT:
        return None
    return (f"this repository's merge policy is person ({why}), so an agent opens drafts and a person merges, "
            f"from their own terminal, and {what} is refused. Report the pull request to the person. See "
            f"{POLICY_PAGE} and {PAGE}")


def _bases(event, call):
    """The folders a relative path in this call may be read from: the call's own folder when the parser followed
    every cd; else each folder a cd named, alone and joined to the ones before it, from the session's folder, as
    `secrets_shell` and the git folder's guard read a cd they cannot follow (fix round 2)."""
    if call.get("cwd") is not None:
        return [call["cwd"]]
    folders, joined, found = list(call.get("cd_folders") or ()), "", []
    for folder in folders:
        found.append(folder)
        joined = folder if folder.startswith(("/", "~")) or not joined else posixpath.join(joined, folder)
        found.append(joined)
    return found or [None]


def _folder(base, event):
    """A folder a cd named, with `~` and `~/...` expanded from the home folder, so every placement reads it alike
    (perf round 1)."""
    if base is None or not base.startswith("~"):
        return base
    home = _home(event)
    if not home:
        return base
    home = home.replace("\\", "/")
    if base == "~":
        return home
    return posixpath.join(home, base[2:]) if base.startswith("~/") else base


def _placed(text, event, call):
    """The path as written, and each absolute path it may name, folded, placed from the session's folder with its
    symbolic links resolved, so a relative write after a cd is judged where it may land."""
    home = _home(event) if text.startswith("~") else None
    return [text] + [gitrules.place(text, _cwd(event), _folder(base, event), home) or "" for base in _bases(event, call)]


NEAR_ABOVE = re.compile(r"(?:^|/)docs(?:/records(?:/reviews)?)?/?$", re.I)


def _above(path, event):
    """True when the path, placed, is `docs/`, `docs/records/` or `docs/records/reviews/` of a working copy of this
    repository: a write there moves, copies over or removes the records whole. A path elsewhere is not judged here
    (fix rounds 2 and 3)."""
    folded = _norm(path, _windows(event))
    if not (folded.startswith("/") or WINDOWS.match(folded)):
        return False
    return any(folded in (f"{top}/docs", f"{top}/docs/records", f"{top}/docs/records/reviews") for top in _tops(event))


def _writes_evidence(call, event):
    for write in call.get("writes") or ():
        path = write.get("path") or ""
        placed = _placed(path, event, call)
        if any(NEAR_ABOVE.search(where) for where in placed if where) and \
                any(_above(where, event) for where in placed if where):
            return (f"{write.get('path')} is a folder that holds the review's records, so a write to it moves, "
                    f"copies over or removes them whole. Only the review's commands write them. See {PAGE}")
        for where in placed:
            what = evidence(where)
            if what:
                return (f"{write.get('path')} is {what}. Only ws.py dispatch, ws.py review collect, ws.py review "
                        f"mark and a person's own commands write the records, and the agent tool its transcripts, so "
                        f"a review is judged on what its reviewers wrote. Write a finding's disposition with the edit "
                        f"tool. See {PAGE}")
    for piece, _ in gitrules.named(call):
        for where in _placed(piece, event, call):
            what = evidence(where)
            if what and not _own_command(call, event):     # the worktrees fact, read only when a record is named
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
        refused = _writes_evidence(call, event) or _merges(call, event, config)
        if refused:
            return refused
        found = prcalls.pull_request(call.get("gh")) if call.get("gh") else None
        if found:
            refused = _pull_request(call, found, event)
            if refused:
                return refused
    return None
