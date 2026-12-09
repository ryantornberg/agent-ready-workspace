"""Where a command line runs this workspace's ws.py, read from the shared parser's words. M4 slices G4 and L3; the
reading redesigned after M4 slice L6, under round rule 3, since spelling fixes to it had failed three rounds.

`person_only` and `review_gate` read a ws.py call through this module, in two ways, chosen by what the caller does
with the answer. It holds names and rules only, imports only `re` and the engine's `secretrules`, and reads no file.

- To refuse, read broadly (`readings(call)`): ws.py or a launcher, `wslib/launch.sh` or `wslib/start.py`, as the
  program, or each word a Python or a shell is given that names one, wherever it stands among the runner's words.
  It follows no option grammar, and the caller refuses when any reading does, so no option can hide the script:
  `python3 -O ws.py merge`, `bash -O extglob ws.py` and `python3 -X ws.py ws.py merge`, whose first ws.py is an
  option's value, read alike. The words a runner such as xargs supplies when the command runs count as one more
  word computed then.
- To exempt, read narrowly (`read(call)`): ws.py only as the program or the runner's first operand, its
  options walked, and nothing after `-c`, `-m` or an option the walk cannot place. A wrong answer there refuses a
  line it might have passed; the reverse needs a single-letter option that takes a value and that the walk does not
  know, and a file the agent wrote, as the README's limits say of every guard.

The option walk had been the refusals' reading too, and each review found a spelling it misread: a shortened or
computed `--root`, then Python's `-O` taken for bash's, then a command word xargs supplies (M4 slice L6, review rows
4, 19, 39, 74 and 78). The broad reading's first form read only the first word that names a starter, so a decoy
given as an option's value hid the script (the follow-up's review, rows 4 and 28). What the broad reading still does
not see, the README's limits name: a runner the parser does not read, a script path computed when the line runs, and
an interpreter or a script that calls the engine.

    readings(call) -> [(words, at, first, computed)], one for each word that may start ws.py
    read(call) -> (words, at, first, computed) when the call runs ws.py read narrowly, else None
    starters(words) -> the indexes in words that may start ws.py, read broadly
    starter(words) -> the index of ws.py or its launcher in words, read narrowly, or None
    ws_arguments(words, at) -> the index where ws.py's own arguments start, or None when it runs something else
"""
import re

from . import secretrules

STARTERS = ("ws.py", "launch.sh", "start.py")
RUNNERS = re.compile(r"^(?:python[\d.]*|py|sh|bash|zsh|dash|ksh)$")   # each runs its first operand as a script
PYTHON = re.compile(r"^(?:python[\d.]*|py)$")
# The narrow walk's options that take the next word as their value, each runner's own: Python's `-O` takes none, a
# shell's takes one (the follow-up's review, round 2, row 43).
VALUES = {"python": ("-X", "-W", "-Q"), "shell": ("-o", "-O")}
STOPS = {"python": ("c", "m", "i"), "shell": ("c", "i")}   # code, a module, or standard input after the script
VERSION = re.compile(r"^-\d+(?:\.\d+)?$")                   # the Windows launcher's `py -3` or `py -3.11`


def _gate(words):
    """"program" when the program is ws.py or a launcher, "python" or "shell" when it is a runner, else None."""
    name = secretrules.program_name(words[0])
    if name in STARTERS:
        return "program"
    if RUNNERS.match(name):
        return "python" if PYTHON.match(name) else "shell"
    return None


def starters(words):
    """The indexes in words that may start ws.py: the program when it is ws.py or a launcher, else each word a Python
    or a shell is given that names one. A file name another program is given, such as `wc -l ws.py`, is not one."""
    kind = _gate(words)
    if kind == "program":
        return [0]
    if kind is None:
        return []
    return [index for index, word in enumerate(words[1:], 1) if secretrules.program_name(word) in STARTERS]


def starter(words):
    """The index in words of ws.py or its launcher when the command runs it: as the program, or as the first operand
    of a Python or a shell, read over that runner's options. It gives None after `-c`, `-m` or `-i`, and after an
    option the walk cannot place, such as `-OX` or `--rcfile`, which may take the next word as its value (the
    follow-up's instruction review of round 1). Only a single-letter flag, one of the runner's `VALUES` with its
    value, or the Windows launcher's version, is passed over."""
    kind = _gate(words)
    if kind == "program":
        return 0
    if kind is None:
        return None
    skip = False
    for index, word in enumerate(words[1:], 1):
        if skip:
            skip = False
        elif word.startswith("-") and not word.startswith("--") and any(c in STOPS[kind] for c in word[1:2]):
            return None                          # code, a module, or standard input, not only a script
        elif word in VALUES[kind]:
            skip = True
        elif word.startswith("-") and not (re.fullmatch(r"-[A-Za-z]", word) or
                                           (secretrules.program_name(words[0]) == "py" and VERSION.match(word))):
            return None                          # an option whose value the walk cannot place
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


def _words(call):
    """(the call's words, its program first; the indexes of those computed when the command runs). A runner that
    supplies words when the command runs, such as xargs, adds one word at the end, computed then, which stands for
    them."""
    words = [call.get("program") or ""] + list(call.get("args") or [])
    computed = {index + 1 for index in call.get("dynamic_args") or ()}
    if call.get("runtime_args"):
        computed.add(len(words))
        words.append(f"(the words {call['runtime_args']} supplies)")
    return words, computed


def readings(call):
    """Each reading of the call as a run of ws.py, read broadly, to refuse: (the call's words; the index of ws.py or
    its launcher; the index where ws.py's own arguments start; the indexes of the words computed when the command
    runs), one for each word that may start it. A launcher that runs another script is no reading."""
    words, computed = _words(call)
    found = []
    for at in starters(words):
        first = ws_arguments(words, at)
        if first is not None:
            found.append((words, at, first, computed))
    return found


def read(call):
    """The one reading of the call as a run of ws.py, read narrowly, to exempt, as `readings` gives each; else
    None."""
    words, computed = _words(call)
    at = starter(words)
    first = ws_arguments(words, at) if at is not None else None
    return None if first is None else (words, at, first, computed)
