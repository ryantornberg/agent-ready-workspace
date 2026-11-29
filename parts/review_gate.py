"""Hook: refuse an agent's resume or continue of an agent session, so a dispatched reviewer stays one turn.

A review dimension counts only on a fresh session that `python3 ws.py dispatch` started, whose transcript holds the
prompt it was sent and no other person's turn (M4 slice L2; wslib/collect.py). Resuming or continuing that session
adds a turn the author typed, which is the author briefing the critic. The collector refuses such a transcript; this
hook stops an agent from making one. Before a shell command, it refuses:

- `claude` with `--resume`, `-r`, `--continue`, `-c`, `--from-pr` or `--session-id`, in a cluster of short flags
  too, such as `-pc`;
- `codex` with a `resume` word, which is how `codex resume` and `codex exec resume` pick up a session.

It refuses them for any session, not only one a dispatch record names: a dispatch record sits uncommitted in the
working copy that ran the dispatch, which another working copy cannot read, and `--continue` and `--last` name no
session at all. An agent has no other reason to resume a headless session from the shell. A person's own terminal
runs no hook, so a person may still resume any session.

It reads the command line with the shared parser, wslib/shell.py, so it follows separators, `sh -c`, `eval` and
wrappers. It does not judge a program word that is a variable, which `no_admin_merge` already refuses, a program
started by another name, such as through `npx` or an alias, or a script. Slice L3 adds this part's pull-request
refusals, and its "cap" is the most review sessions one pull request's review may start.
"""
import re

from wslib import shell

KIND = "hook"
EVENT = "before-shell"
PAGE = "docs/playbooks/review-orchestrator.md"
CLAUDE_LONG = ("--resume", "--continue", "--from-pr", "--session-id")
CLAUDE_SHORT = set("rc")


def _claude(arguments):
    for argument in arguments:
        if argument == "--":
            return None
        if argument.startswith("--") and argument.split("=", 1)[0] in CLAUDE_LONG:
            return argument.split("=", 1)[0]
        if re.fullmatch(r"-[A-Za-z]+", argument) and CLAUDE_SHORT & set(argument[1:]):
            return argument
    return None


def decide(event, config):
    command = event.get("command") or ""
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
