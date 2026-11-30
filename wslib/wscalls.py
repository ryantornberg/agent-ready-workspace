"""Where a command line runs this workspace's ws.py, read from the shared parser's words. M4 slices G4 and L3.

`person_only` and `review_gate` read a ws.py call the same way through this module: ws.py as the program, as the
script a Python or a shell runs (`python3 -X utf8 ws.py`), or through the launchers `wslib/launch.sh` and
`wslib/start.py`. It holds names and rules only, imports only `re` and the engine's `secretrules`, and reads no file.

    starter(words) -> the index of ws.py or its launcher in words, or None
    ws_arguments(words, at) -> the index where ws.py's own arguments start, or None when it runs something else
    script(words, at) -> the word naming the file that runs: ws.py itself, or the launcher
"""
import re

from . import secretrules

STARTERS = ("ws.py", "launch.sh", "start.py")
RUNNERS = re.compile(r"^(?:python[\d.]*|py|sh|bash|zsh|dash|ksh)$")   # each runs its first operand as a script
RUNNER_VALUES = ("-X", "-W", "-o", "-O")                             # their options that take the next word


def starter(words):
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


def ws_arguments(words, at):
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




def script(words, at):
    """The word that names the file the call runs: ws.py, or the launcher, which runs the workspace's own ws.py."""
    return words[at]
