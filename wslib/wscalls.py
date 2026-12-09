"""Where a command line runs this workspace's ws.py, read from the shared parser's words. M4 slices G4 and L3; the
reading redesigned after M4 slice L6, under round rule 3, since spelling fixes to it had failed three rounds.

`person_only` and `review_gate` read a ws.py call through this module, in two ways, chosen by what the caller does
with the answer. It holds names and rules only, imports only `re` and the engine's `secretrules`, and reads no file.

- To refuse, read broadly (`read(call)`): ws.py or a launcher, `wslib/launch.sh` or `wslib/start.py`, as the
  program, or any word a Python or a shell is given that names one, wherever it stands among the runner's words. It
  follows no option grammar, so no option can hide the script: `python3 -O ws.py merge` and `bash -O extglob ws.py`
  read alike. The words a runner such as xargs supplies when the command runs count as one more word computed then.
- To exempt, read narrowly (`read(call, strict=True)`): ws.py only as the program or the runner's first operand, its
  options walked, and nothing after `-c` or `-m`. A wrong answer there refuses a line it might have passed, never
  the reverse.

The option walk had been the refusals' reading too, and each review found a spelling it misread: a shortened or
computed `--root`, then Python's `-O` taken for bash's, then a command word xargs supplies (M4 slice L6, review rows
4, 19, 39, 74 and 78). What the broad reading still does not see, the README's limits name: a runner the parser does
not read, a script path computed when the line runs, and an interpreter or a script that calls the engine.

    read(call, strict=False) -> (words, at, first, computed) when the call runs ws.py, else None
    starter(words, strict=False) -> the index of ws.py or its launcher in words, or None
    ws_arguments(words, at) -> the index where ws.py's own arguments start, or None when it runs something else
"""
import re

from . import secretrules

STARTERS = ("ws.py", "launch.sh", "start.py")
RUNNERS = re.compile(r"^(?:python[\d.]*|py|sh|bash|zsh|dash|ksh)$")   # each runs its first operand as a script
RUNNER_VALUES = ("-X", "-W", "-o", "-O")      # the strict walk's options that take the next word, Python's and a shell's


def starter(words, strict=False):
    """The index in words of ws.py or its launcher when the command runs it: as the program, or as a word a Python or
    a shell is given. A file name another program is given, such as `wc -l ws.py`, is not one. strict: only as the
    runner's first operand, read over its options."""
    if secretrules.program_name(words[0]) in STARTERS:
        return 0
    if not RUNNERS.match(secretrules.program_name(words[0])):
        return None
    if not strict:
        return next((index for index, word in enumerate(words[1:], 1)
                     if secretrules.program_name(word) in STARTERS), None)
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


def read(call, strict=False):
    """(the call's words, its program first; the index of ws.py or its launcher; the index where ws.py's own
    arguments start; the indexes of the words computed when the command runs) when the call runs ws.py, else None.
    A runner that supplies words when the command runs, such as xargs, adds one word at the end, computed then,
    which stands for them."""
    words = [call.get("program") or ""] + list(call.get("args") or [])
    at = starter(words, strict)
    first = ws_arguments(words, at) if at is not None else None
    if first is None:
        return None
    computed = {index + 1 for index in call.get("dynamic_args") or ()}
    if call.get("runtime_args"):
        computed.add(len(words))
        words.append(f"(the words {call['runtime_args']} supplies)")
    return words, at, first, computed
