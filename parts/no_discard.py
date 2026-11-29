"""Hook: while another live session holds the main working copy, refuse git commands that drop its work.

Two sessions share the main working copy's files, index and branch, and every worktree shares one stash.
A hard reset, a forced checkout or a stash drop by one session erases the other's uncommitted work. This guard
is active only while the writing-session lease is held by a live session other than this one (decision 0005),
so a person working with one session sees no change. A lease that cannot be read counts as held.

While it is active:

- In the main working copy: hard reset, `reset --keep` and `--merge`, a whole-tree checkout or restore,
  `checkout -f`, `switch -f`, `read-tree -u --reset`, any clean that is not a dry run (clean.requireForce may be
  off), a stash write, and the rebase family (rebase, cherry-pick, a rebasing pull, anything with autostash) are
  refused. So are, from M4 slice G4, `checkout-index` with `-f` or `-a`, `update-ref` of HEAD or a branch, a
  `restore` of the working tree, a `checkout` that names paths (after `--`, after a tree-ish, or with --ours,
  --theirs or --patch), a `git rm` of the working tree, and the whole-index forms: `restore --staged` or `rm
  --cached` of the whole tree, and a `reset` that names no path. A `checkout` or `reset` of one operand with no `--`
  is judged by what the operand is in the main copy, from the `working_copies` fact: a checkout of a path that is
  no revision is refused, and so is a reset to a revision; an operand git could not place counts as both. Named
  paths in the index alone pass, as `git restore --staged -- PATH`, `git rm --cached PATH` and `git reset -- PATH`.
  Git reads a unique prefix of a long option as the option, so the parser does, and `reset --har` is a hard
  reset; a prefix that names two options is refused as a command the guard cannot judge. The lease holder is never
  refused, since for that session the guard is not active.
- From any working copy: `stash drop`, `pop` and `clear`, and `update-ref` of `refs/stash` or with `--stdin`,
  which reach the stash every worktree shares, `worktree prune`, and `worktree remove --force` of a worktree the
  session is not in.
- In a linked worktree, every other form passes.
- A command the guard cannot resolve is refused: a program or subcommand that is a variable, a git subcommand
  that is neither built in nor an alias at hook time, an alias that runs a shell command, arguments supplied at
  run time by xargs or find -exec, or a folder the parser or the runner could not place.
- On a form it decides on, HOME, XDG_CONFIG_HOME or a GIT_CONFIG_* variable set on the command, and an include
  given by -c or GIT_CONFIG_*, count as config writes and are refused, from any working copy.

A git alias is expanded from config at hook time, as git would run it, so an alias that resets hard is judged as a
hard reset and one that runs git status passes. The runner gives the lease, the session's own working copy, each
git folder's kind and the aliases read in each folder (decision 0004, "Shell events"). This part reads the command
through wslib/gitrules.py, which the shell guards share, and looks each call's folder up by the parser's own text.
The parser lists every form it decides on among the forms that drop work, a whole-tree checkout or restore, a stash
write, rebase and cherry-pick included (M3 slice Z); the guard adds only a rebasing pull, which the parser reports
on its own. See docs/decisions/0005-concurrent-sessions-and-the-edit-ledger.md.
"""
import datetime
import posixpath

from wslib import gitrules

KIND = "hook"
EVENT = "before-shell"
NEEDS = ("session", "lease", "working_copies", "aliases")
PAGE = "docs/decisions/0005-concurrent-sessions-and-the-edit-ledger.md"

QUIET = ("free", "mine", "other-dead")
SHARED = {"stash drop", "stash pop", "stash clear", "worktree prune", "update-ref of the stash"}
MAIN_ONLY = {"reset --hard", "reset --keep", "reset --merge", "switch --force", "checkout --force",
             "read-tree --reset -u", "clean --force", "clean", "autostash", "whole-tree checkout",
             "whole-tree restore", "stash write", "rebase", "cherry-pick", "pull --rebase", "checkout-index",
             "update-ref of a branch", "restore of paths", "checkout of paths", "rm of paths",
             "restore --staged of the whole tree", "rm --cached of the whole tree", "reset of the whole index",
             "reset to a revision"}
# One operand that may be a revision or a path: (the form, what the operand is when it drops work, the form it is then).
ONE_OPERAND = {"checkout of one operand": ("path", "checkout of paths"),
               "reset of one operand": ("revision", "reset to a revision")}


def forms(git):
    """The forms of this git call that can drop work: the parser's, and a rebasing pull."""
    found = set(git.get("discard") or ())
    if git.get("pull_rebase"):
        found.add("pull --rebase")
    return found


def _way_round(git):
    """What to run instead when git could not say whether a checkout's or a reset's one operand is a path."""
    if git.get("subcommand") == "checkout":
        return ("For a branch, run git switch BRANCH; for a path, work in a worktree of your own, since git checkout "
                "-- PATH is refused here too.")
    return ("For a path, write it after --, as git reset -- PATH, which passes; for a revision, work in a worktree of "
            "your own.")


def _holder(lease):
    holder = lease.get("holder") or {}
    if not holder:
        return "a session whose lease cannot be read"
    since = ""
    if isinstance(holder.get("taken"), (int, float)):
        since = " since " + datetime.datetime.fromtimestamp(holder["taken"]).strftime("%Y-%m-%d %H:%M")
    return f"session {str(holder.get('session', '?'))[:8]}{since}"


def decide(event, config):
    lease = event.get("lease") or {}
    if lease.get("state") in QUIET:
        return None
    copies = event.get("working_copies") or {}
    own = event.get("own_working_copy")
    who = _holder(lease)
    calls, why_aliases = gitrules.read(event)
    for call in calls:
        why = gitrules.unresolved(call, why_aliases)
        if why:
            return (f"another live agent session ({who}) holds the main working copy, and this command cannot be "
                    f"judged: {why}. Write it with literal words, or run it in a worktree of your own. See {PAGE}")
        git = call.get("git")
        if not git:
            continue
        found = forms(git)
        if not found:
            continue
        changed = gitrules.config_write(call)
        if changed:
            return (f"another live agent session ({who}) holds the main working copy, and {changed}, so this guard "
                    f"cannot judge it. Run it without that setting. See {PAGE}")
        folder = git.get("folder")
        fact = copies.get(folder) if folder is not None else None
        if folder is None or not fact or fact.get("unresolved"):
            reason = git.get("folder_unresolved") or (fact or {}).get("unresolved") or "no fact for its folder"
            return (f"another live agent session ({who}) holds the main working copy, and the folder this "
                    f"git {git.get('subcommand')} acts on cannot be placed ({reason}). Run it from a worktree of "
                    f"your own, with a literal folder. See {PAGE}")
        kind = fact.get("kind")
        if kind == "other":
            continue
        shared = sorted(found & SHARED)
        if shared:
            return (f"git {shared[0]} reaches the stash or the worktree list every working copy shares, and "
                    f"another live agent session ({who}) is working here, and no one can tell whose entry it is. "
                    f"Leave them. To set work aside, commit it on your own branch instead of stashing; to get a "
                    f"stash of your own back, use git stash apply with its id. See {PAGE}")
        if "worktree remove --force" in found:
            for operand in _remove_operands(git):
                target = copies.get(posixpath.join(folder, operand))
                if not target or target.get("unresolved"):
                    return (f"another live agent session ({who}) is working here, and the worktree {operand} "
                            f"cannot be placed. Remove only your own worktree, without --force. See {PAGE}")
                if target.get("kind") == "main" or (target.get("kind") == "linked" and target.get("top") != own):
                    return (f"git worktree remove --force {operand} removes a worktree another session may be "
                            f"working in, while another live agent session ({who}) is on record. Remove only "
                            f"your own worktree. See {PAGE}")
        if kind == "main":
            for form, (drops_when, as_form) in ONE_OPERAND.items():
                if form not in found:
                    continue
                what = (fact.get("operands") or {}).get(git.get("operand"), "unresolved")
                if what == "unresolved":
                    return (f"another live agent session ({who}) holds the main working copy, and git did not say in "
                            f"time, or was not asked, whether {git.get('operand')} is a revision or a path, so this "
                            f"git {git.get('subcommand')} may drop that session's work. {_way_round(git)} See {PAGE}")
                if what == drops_when:
                    found.add(as_form)
            drops = sorted(found & MAIN_ONLY)
            if drops:
                return (f"git {drops[0]} in the main working copy can drop the work of another live agent session "
                        f"({who}), which holds it. Work in a worktree of your own, started from the remote's main so "
                        f"it holds none of that session's commits: git worktree add --no-track -b BRANCH "
                        f".claude/worktrees/NAME origin/main, and run it there. See {PAGE}")
    return None


def _remove_operands(git):
    args = git.get("args") or []
    rest = args[1:] if args[:1] == ["remove"] else args
    operands, ended = [], False
    for word in rest:
        if not ended and word == "--":
            ended = True
        elif ended or not word.startswith("-"):
            operands.append(word)
    return operands
