"""A batch of eval runs: every agent run started under one yes from the maintainer, counted across calls of run.py.

    python3 evals/run.py fix-a-bug --batch R3 --count 135      opens the batch R3
    python3 evals/run.py nightly-job --batch R3                goes on with it

The count sits in evals/runs/batch-NAME.json, which is committed with the records it paid for. Each run is written
there before its agent starts, so a probe, a run that failed and a run whose call was stopped all count. Each session
an agent hands work to inside its run counts too, read from the run's transcript. Until a run ends, room is held for
its helpers: as many as the case asks for, or as many as another run of the case has used. A run starts only while
the count has room for it beside what is held, so it may wait for a run before it to end. A run's own helpers cannot
be stopped, so a batch can still pass its count; its report says so.

Calls of run.py may go on at the same time, in one working copy: each change to the file is made under a lock file
beside it. Another working copy has its own file, so one batch stays in one working copy. The lock is this file's own,
not the engine's (wslib/lease.py), since nothing here comes from the engine. The engine's is freed when its process
dies; this one is a file that stays when its call is killed in the moment it holds it, and then every later change is
refused, with the file to delete named: the count fails closed.

The usage check runs before a call starts its first run. It reads USAGE, a file outside the repository that the
maintainer's own tooling writes:

    {"read_at": "2026-12-07T09:30:00+00:00", "max_age_minutes": 60,
     "readings": {"week": 41, "five_hours": 12}, "limits": {"week": 70, "five_hours": 80}}

Each limit is compared with the reading of the same name. One reading over its limit refuses the call. No file means
the check is off. A file that is too old, or that does not give a reading for each limit, is an unknown reading: the
call is refused, and the file's age is named, unless the batch was opened with --without-reading, because the
maintainer's yes allowed that. A known reading over its limit is refused even then. Readings are printed, and never written
to the batch file, which is public.

This file sits outside every eval record's hash: it decides only whether a run starts, and changes nothing an agent
is given, so tuning it stales no record. Standard library only, and nothing from the engine.
"""
import contextlib
import datetime
import json
import math
import os
import pathlib
import re
import threading
import time

NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,39}")
LARGEST = 150               # runs one batch may hold, helpers included
LOCK_WAIT = 30.0            # seconds to wait for another call's change to the file
USAGE = pathlib.Path("~/.config/agent-ready-workspace/eval-usage.json")
MAX_AGE = 60                # minutes a reading stays good, when the file sets no max_age_minutes
CLOCKS_DIFFER = 5           # minutes a reading may lie ahead of this clock


class Refused(Exception):
    """The batch does not allow this."""


def helpers_asked_for(case):
    """How many sessions a run of the case is expected to start: one when a grader looks for a dispatch, else none."""
    for grader in case.get("graders", []):
        if grader.get("type") != "none" and any(isinstance(m, dict) and m.get("kind") == "dispatch"
                                                for m in (grader, grader.get("first"), grader.get("then"))):
            return 1
    return 0


def helpers_in(actions):
    """How many sessions a run's transcript shows the agent starting."""
    return sum(1 for action in actions if action.get("kind") == "dispatch")


class Batch:
    """One batch, as this call sees it. Nothing is written until the first run starts."""

    def __init__(self, folder, name, count=None, without_reading=False):
        if not name or not NAME.fullmatch(name):
            raise Refused("name the batch this run belongs to with --batch NAME, in letters, digits, dots, dashes and "
                          "underscores: every run needs the maintainer's yes, and a batch is the runs of one yes")
        self.name, self.path = name, pathlib.Path(folder) / f"batch-{name}.json"
        self._changed, self._mine = threading.Condition(), set()
        held = self._read()
        if held is None:
            if count is None:
                raise Refused(f"no batch {name} is open here; open it with --count and the number of runs its yes allowed")
            if not 1 <= count <= LARGEST:
                raise Refused(f"a batch holds 1 to {LARGEST} runs, helpers included, not {count}")
            held = {"batch": name, "count": count, "without_reading": bool(without_reading), "runs": []}
        elif count is not None and count != held["count"]:
            raise Refused(f"batch {name} was opened with a count of {held['count']}, not {count}; more runs need a new "
                          f"yes, which is a new batch")
        elif without_reading and not held["without_reading"]:
            raise Refused(f"batch {name} was opened without --without-reading; a run without a usage reading needs a yes "
                          f"that allowed it, which is a new batch")
        self._header = {key: held[key] for key in ("batch", "count", "without_reading")}
        self.count, self.without_reading = held["count"], held["without_reading"]

    def _read(self):
        """The file's content, or None when there is none. A file that cannot be read stops everything."""
        try:
            held = json.loads(self.path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return None
        except (OSError, ValueError) as error:
            raise Refused(f"{self.path.name} cannot be read ({error}), so its runs cannot be counted")
        runs = held.get("runs") if isinstance(held, dict) else None
        if not isinstance(runs, list) or not all(
                isinstance(run, dict) and _whole(run.get("held")) and (run.get("helpers") is None or _whole(run["helpers"]))
                for run in runs) or not _whole(held.get("count")) or not isinstance(held.get("without_reading"), bool):
            raise Refused(f"{self.path.name} is not a batch file, so its runs cannot be counted")
        if held.get("batch") != self.name:      # a file system that ignores letter case finds another batch's file
            raise Refused(f"{self.path.name} holds the batch {held.get('batch')}, not {self.name}")
        return held

    @contextlib.contextmanager
    def _file(self):
        """The file's content, to change: read and written back while no other call can."""
        lock, until = self.path.with_name(self.path.name + ".lock"), time.monotonic() + LOCK_WAIT
        self.path.parent.mkdir(parents=True, exist_ok=True)
        while True:
            try:
                os.close(os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
                break
            except (FileExistsError, PermissionError):      # Windows gives the second while the lock is being removed
                if time.monotonic() > until:
                    raise Refused(f"another call has held {lock.name} for {LOCK_WAIT:.0f} seconds; when no run.py is "
                                  f"going, delete that file")
                time.sleep(0.02)
        try:
            held = self._read() or {**self._header, "runs": []}
            if {key: held[key] for key in self._header} != self._header:
                raise Refused(f"another call opened batch {self.name} with other terms")
            yield held
            fresh = self.path.with_name(self.path.name + ".new")
            fresh.write_text(json.dumps(held, indent=1) + "\n", encoding="utf-8")
            os.replace(fresh, self.path)
        finally:
            lock.unlink()

    @staticmethod
    def _used(runs, but=()):
        """(the runs and helpers that count, the room held for helpers of runs not ended), leaving out the holds of
        the runs numbered in but."""
        most = {}
        for run in runs:
            most[run.get("case")] = max(most.get(run.get("case"), 0), run.get("helpers") or 0)
        used = len(runs) + sum(run.get("helpers") or 0 for run in runs)
        return used, sum(max(run["held"], most[run.get("case")]) for number, run in enumerate(runs)
                         if run.get("helpers") is None and number not in but)

    def room(self):
        """How many more runs and helpers the count has room for now."""
        used, holds = self._used((self._read() or {"runs": []})["runs"])
        return max(0, self.count - used - holds)

    def start(self, case, label, held=0, stopped=lambda: False):
        """Count one run, before its agent starts, and return its number for end(). Waits while only the room held for
        this call's own runs is in the way. Raises Refused when the count has no room, or once stopped() says that the
        call starts nothing more, which may come true while it waits."""
        with self._changed:
            while True:
                if stopped():
                    raise Refused("a run before it could not go on")
                with self._file() as content:
                    runs = content["runs"]
                    used, holds = self._used(runs)
                    if used + holds < self.count:
                        runs.append({"case": case, "run": label, "started": _now().isoformat(timespec="seconds"),
                                     "held": held, "helpers": None})
                        self._mine.add(len(runs) - 1)
                        return len(runs) - 1
                    waits = used + self._used(runs, self._mine)[1] < self.count and bool(self._mine)
                if not waits:
                    raise Refused(f"batch {self.name} is full: {used} of {self.count} used"
                                  + (f", and room held for {holds} helper(s) of runs that have not ended" if holds else "")
                                  + "; more runs need a new yes, which is a new batch")
                self._changed.wait()

    def end(self, number, helpers, result):
        """Say how a run ended, and how many sessions its agent started. When that cannot be written, the run stays
        counted as one that has not ended, with its room held, and the runs waiting for it are woken all the same."""
        with self._changed:
            try:
                with self._file() as content:
                    content["runs"][number].update({"helpers": helpers, "result": result})
            finally:
                self._mine.discard(number)
                self._changed.notify_all()

    def lost(self, number):
        """This call stopped following a run without seeing it end: it stays counted, with its room held."""
        with self._changed:
            self._mine.discard(number)
            self._changed.notify_all()

    def report(self):
        """The batch in one line."""
        runs = (self._read() or {"runs": []})["runs"]
        used, _ = self._used(runs)
        line = f"batch {self.name}: {used} of {self.count} used: {len(runs)} run(s) started and {used - len(runs)} helper(s)"
        open_ = sum(1 for run in runs if run.get("helpers") is None)
        if open_:
            line += f"; {open_} run(s) have not ended, so their helpers are not counted yet"
        if used > self.count:
            line += f". It passed its count by {used - self.count}: tell the maintainer"
        return line


def _whole(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _now():
    return datetime.datetime.now(datetime.timezone.utc)


def check_usage(without_reading=False, path=None, now=None):
    """What the usage file says, as a line to print. Raises Refused when it refuses the call; see the module's
    docstring. without_reading: the batch's yes allowed a run whose reading is unknown."""
    path = pathlib.Path(path or USAGE).expanduser()
    try:
        content = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return "usage check off: there is no usage file"
    except (OSError, ValueError) as error:
        return _unknown(f"the usage file cannot be read ({type(error).__name__})", without_reading)
    content = content if isinstance(content, dict) else {}
    readings, limits = content.get("readings"), content.get("limits")
    if not isinstance(readings, dict) or not isinstance(limits, dict) or not limits \
            or not all(_number(value) for value in limits.values()):
        return _unknown("the usage file gives no readings with limits to hold them to", without_reading)
    try:
        read_at = datetime.datetime.fromisoformat(re.sub(r"[Zz]$", "+00:00", content["read_at"]))
        age = ((now or _now()) - read_at).total_seconds() / 60
    except (KeyError, TypeError, ValueError):     # TypeError too: a time with no zone cannot be compared
        return _unknown("the usage file does not say when it was read, as a time with its zone in read_at", without_reading)
    allowed = content.get("max_age_minutes", MAX_AGE)
    if not _number(allowed) or age > allowed or age < -CLOCKS_DIFFER:
        return _unknown(f"the usage reading is {_age(age)}, and counts as known for "
                        f"{f'{allowed:g} minutes' if _number(allowed) else 'a time it does not give as a number'}",
                        without_reading)
    over = [f"{name} is at {readings[name]:g}, over its limit of {limit:g}" for name, limit in sorted(limits.items())
            if _number(readings.get(name)) and readings[name] > limit]
    if over:
        raise Refused(f"the usage reading is over: {'; '.join(over)}. Nothing was started; run again when it has fallen")
    missing = sorted(name for name in limits if not _number(readings.get(name)))
    if missing:
        return _unknown(f"the usage file gives a limit and no reading for {', '.join(missing)}", without_reading)
    return "usage reading under its limits: " + ", ".join(f"{name} {readings[name]:g} of {limits[name]:g}"
                                                          for name in sorted(limits)) + f", {_age(age)}"


def _age(minutes):
    if minutes < -CLOCKS_DIFFER:
        return f"{-minutes:.0f} minutes ahead of this clock"
    return f"{max(0, minutes):.0f} minutes old" if minutes < 120 else f"{minutes / 60:.0f} hours old"


def _unknown(why, without_reading):
    if without_reading:
        return f"{why}; the batch's yes allowed a run without a reading"
    raise Refused(f"{why}, so the usage is unknown. Nothing was started; renew the reading, or open a batch with "
                  f"--without-reading if the maintainer's yes allowed that")
