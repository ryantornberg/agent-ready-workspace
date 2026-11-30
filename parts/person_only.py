"""Hook: refuse an agent's run of a `ws.py` command only a person runs. M4 slice G4.

Some commands exist so a person can step past a rule from their own terminal, where the agent's hooks do not run:

- `ws.py ledger --close` closes the edit ledger for a person's own commit. An agent whose commit `edit_ledger`
  refused would sweep another session's edits into it;
- `ws.py review cap` raises the cap of review sessions for one branch (M4 slice L1);
- `ws.py review accept`, a person's acceptance of a rebased review mark (M4 slice L3), and `ws.py teach-back`,
  which slice L5 adds; it is listed here now so the command is refused from the day it lands.

Each is refused wherever the parser finds it: `python3 ws.py`, `./ws.py`, the launcher `wslib/launch.sh` and
`wslib/start.py`, behind a wrapper, in `sh -c` text or after `cd`. argparse reads a unique prefix of a long option
as the option, so `--clo` counts as `--close`. A command word that is not literal, the one after ws.py or review's
own, is refused, since it may spell one of them; other words may be variables, as in `ledger --add $F`, and so is any command the one rule leaves unresolved, as every shell guard but
`no_stage_all` refuses one (decision 0022). The commands refuse
themselves too, when the agent tool's marker variable is set or standard input is not a terminal, so a spelling
this hook does not read still stops there (wslib/review.py, `not_a_person`). What it cannot see, the README says:
an interpreter or a script that runs the command, and a line built to hide the marker and the terminal.
See docs/decisions/0005-concurrent-sessions-and-the-edit-ledger.md.
"""
import re

from wslib import secretrules
from wslib import shell

KIND = "hook"
EVENT = "before-shell"
PAGE = "docs/decisions/0005-concurrent-sessions-and-the-edit-ledger.md"

STARTERS = ("ws.py", "launch.sh", "start.py")
ROOT_OPTIONS = ("--root",)                       # ws.py's own options that take a value, before the command
# (command, its second word or None, an option it needs or None, what to do instead): each a person runs from their
# own terminal.
PERSON_ONLY = (
    ("ledger", None, "--close", "If a commit was refused for a file this session wrote through the shell, record it "
                                "with python3 ws.py ledger --add PATH; if it is another session's file, leave it"),
    ("review", "cap", None, "Report the count to the person, who raises the cap if the review should go on"),
    ("review", "accept", None, "Report the rebased mark to the person, who accepts it from a terminal or asks for "
                               "a review of the tip"),
    ("teach-back", None, None, "Ask the person to run it"),
)


RUNNERS = re.compile(r"^(?:python[\d.]*|py|sh|bash|zsh|dash|ksh)$")   # each runs its first operand as a script
RUNNER_VALUES = ("-X", "-W", "-o", "-O")                             # their options that take the next word


def _starter(words):
    """The index in words of ws.py or its launcher when the command runs it: as the program, or as the script a
    Python or a shell runs. A file name another program is given, such as `wc -l ws.py`, is not one."""
    if secretrules.program_name(words[0]) in STARTERS:
        return 0
    name = secretrules.program_name(words[0])
    if not RUNNERS.match(name):
        return None
    skip = False
    for index, word in enumerate(words[1:], 1):
        if skip:
            skip = False
        elif word in ("-c", "-m") or (word.startswith("-") and word[1:2] in ("c", "m") and not word.startswith("--")):
            return None                          # code or a module, not a script
        elif word in RUNNER_VALUES:
            skip = True
        elif not word.startswith("-"):
            return index if secretrules.program_name(word) in STARTERS else None
    return None


def _positionals(words):
    """The words that are not options, ws.py's own `--root VALUE` skipped."""
    out, skip = [], False
    for word in words:
        if skip:
            skip = False
        elif word in ROOT_OPTIONS:
            skip = True
        elif not word.startswith("-"):
            out.append(word)
    return out


def _ws_arguments(words, at):
    """The index in words where ws.py's own arguments start, or None when the starter runs something else. ws.py's
    follow it. The launcher takes a script first, `wslib/launch.sh ws.py ...`, or ws.py's arguments straight away,
    as older wiring sends them; `wslib/start.py` takes the workspace folder first, then the same (G4 fix round 2).
    A script other than ws.py, or `-m MODULE`, is not ws.py."""
    name = secretrules.program_name(words[at])
    first = at + 1
    if name == "start.py":
        first += 1                                # the workspace folder
    if name in ("launch.sh", "start.py") and first < len(words):
        if words[first] == "-m":
            return None
        if words[first].endswith(".py"):
            if secretrules.program_name(words[first]) != "ws.py":
                return None
            first += 1
    return first


def _computed_command(call, first):
    """The word that names the ws.py command, or review's own command, when it is not literal; else None. Other words
    may be variables, such as the paths of `ledger --add $F`, which agents record that way. first: the index in the
    call's words, its program first, where ws.py's own arguments start."""
    words, dynamic = list(call["args"]), set(call["dynamic_args"])
    seen, skip = [], False
    for index in range(first - 1, len(words)):
        word = words[index]
        if skip:
            skip = False
            continue
        if word in ROOT_OPTIONS:
            skip = True
            continue
        if word.startswith("-") and index not in dynamic:
            continue
        if index in dynamic:
            return word
        seen.append(word)
        if seen[0] != "review" or len(seen) == 2:
            return None
    return None


def _has_option(words, option):
    """True when a word is the option or a prefix argparse reads as it: --cl and longer, for --close."""
    for word in words:
        name = word.split("=", 1)[0]
        if len(name) >= 4 and option.startswith(name):
            return True
    return False


def _person_only(words):
    """(the person-only command these words run, as text, what to do instead), or None."""
    positionals = _positionals(words)
    if not positionals:
        return None
    for command, second, option, instead in PERSON_ONLY:
        if positionals[0] != command:
            continue
        if second is not None and positionals[1:2] != [second]:
            continue
        if option is not None and not _has_option(words, option):
            continue
        return " ".join(word for word in (command, second, option) if word), instead
    return None


def decide(event, config):
    command = event.get("command") or ""
    why = shell.unresolved(command)       # the one rule (decision 0022), which every shell guard but two applies
    if why:
        return (f"this command cannot be judged: {why}, so it may run a ws.py command only a person runs. Write it "
                f"with literal words. See {PAGE}")
    for call in shell.analyze(command):
        words = [call["program"] or ""] + list(call["args"])
        at = _starter(words)
        first = _ws_arguments(words, at) if at is not None else None
        if first is None:
            continue
        computed = _computed_command(call, first)
        if computed:
            return (f"the ws.py command word {computed} is not literal, so it may spell a command only a person runs, "
                    f"such as review cap. Write the command with literal words. See {PAGE}")
        found = _person_only(words[first:])
        if found:
            return (f"ws.py {found[0]} is a person's command: a person runs it from their own terminal, where no "
                    f"agent's hook runs. {found[1]}. See {PAGE}")
    return None
