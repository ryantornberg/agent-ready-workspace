"""The defect register's cross-check: `python3 ws.py defects check`. M4 slice L4.

A review finding the author defers names an open row of the defect register, docs/records/defects.md, by quoting
that row's Where cell, such as: deferred: defect register row "wslib/merge.py, ready". The register has no row
numbers, and a row keeps its Where cell when it moves from the open table to the closed one, so the quote finds it
in either table. Backticks and runs of spaces are ignored on both sides, and a Where cell that holds quotes of its own,
such as a heading's name, is quoted whole.

`check` reads the newest findings record of the branch checked out, or the one --record names, and fails each
deferred finding whose register row is closed or missing. `review mark` refuses on the same rule (wslib/mark.py). Both
read the register as HEAD holds it, so a row counts once it is committed.
Until M8's tracker provider, it reads the register's file only: a row in the `filed` state names its tracker key,
and stays in the open table until the fix lands, so it passes.
"""
import pathlib
import re

from . import collect as collects
from . import dispatch as dispatches

REGISTER = "docs/records/defects.md"
QUOTED = re.compile(r"\"(.+)\"|“(.+)”")      # first quote to last, so a quote inside a Where cell stays in it
EXAMPLE = 'deferred: defect register row "wslib/merge.py, ready"'


class DefectsError(dispatches.DispatchError):
    pass


def plain(text):
    """A cell or a quote as it is compared: no backticks or asterisks, one space between words."""
    return " ".join(str(text).replace("`", "").replace("*", "").split())


def register(root):
    """{"open": {Where}, "closed": {Where}, "found": bool}: the Where cell of each row of the register's open and closed
    tables, read plain, as HEAD holds the register, so a row left uncommitted does not count. The tables are the ones
    under the headings "Open" and "Closed". A row with a blank Where cell names nothing and is not read."""
    found = {"open": set(), "closed": set(), "found": False}
    done = collects._git(root, "show", f"HEAD:{REGISTER}", check=False)
    if done.returncode != 0:
        return found
    found["found"] = True
    section = None
    for line in done.stdout.splitlines():
        heading = re.fullmatch(r"##\s+(.+?)\s*", line)
        if heading:
            name = heading.group(1).strip().lower()
            section = name if name in ("open", "closed") else None
            continue
        if section is None or not line.strip().startswith("|"):
            continue
        row = collects.cells(line)
        if len(row) < 2 or not plain(row[1]) or plain(row[0]).lower() == "found" or collects._separator(row):
            continue
        found[section].add(plain(row[1]))
    return found


def quoted(disposition, cells):
    """The cells the disposition quotes whole, in straight or curly double quotes. A cell is looked for as it is, so
    one that holds quotes of its own, such as a heading's name, is still found."""
    text = plain(disposition)
    return [cell for cell in cells if f'"{cell}"' in text or f"\u201c{cell}\u201d" in text]


def deferred_problem(row, found):
    """Why a deferred row's disposition names no open row of the register, or None. row: a findings record's row,
    its disposition in the eighth cell. found: `register`'s answer."""
    disposition = plain(row[7])
    if not disposition.lower().startswith("deferred"):
        return None
    quotes = [plain(a or b) for a, b in QUOTED.findall(disposition)]
    if not found["found"]:
        return f"row {row[0]} is deferred, and there is no defect register, {REGISTER}, to hold it"
    if quoted(disposition, found["open"]):
        return None
    closed = quoted(disposition, found["closed"])
    if closed:
        return (f"row {row[0]} is deferred to the register row \"{closed[0]}\", which is closed: a deferred finding "
                f"names an open row. Fix it here, or defer it to an open row")
    if quotes:
        return (f"row {row[0]} is deferred to \"{quotes[0]}\", which is the Where cell of no row in {REGISTER} at "
                f"HEAD: commit the row, then quote its Where cell, such as {EXAMPLE}")
    return (f"row {row[0]} is deferred and names no row of the defect register: commit a row in {REGISTER}, "
            f"then quote its Where cell, such as {EXAMPLE}")


def branch_records(root, branch):
    """The findings records in the branch's folder. A record is named for its commit's first 12 hex characters; any
    other name is not read (fix round 1, row 19)."""
    folder = pathlib.Path(root) / collects.FINDINGS / dispatches.slug(branch)
    return [path for path in (sorted(folder.glob("*.md")) if folder.is_dir() else ())
            if re.fullmatch(r"[0-9a-f]{12}", path.stem)]


def newest_record(root, branch):
    """The branch's findings record whose commit HEAD holds and is nearest HEAD, or None."""
    best, depth = None, -1
    for path in branch_records(root, branch):
        done = collects._git(root, "rev-parse", "--verify", "-q", "--end-of-options", f"{path.stem}^{{commit}}",
                             check=False)
        commit = done.stdout.strip() if done.returncode == 0 else ""
        if not commit or not collects.ancestor(root, commit, "HEAD"):
            continue
        count = collects._git(root, "rev-list", "--count", commit, check=False).stdout.strip()
        if count.isdigit() and int(count) > depth:
            best, depth = path, int(count)
    return best


def problems(root, record):
    """Every deferred row of one findings record whose register row is closed or missing. A file that is no findings
    record, or that holds a row `read_findings` would drop, is an error: a check that read nothing is no pass."""
    info, found = collects.read_findings(record), register(root)
    if not info["tip"]:
        raise DefectsError(f"{record} is not a findings record: it has no line `### Review of COMMIT`")
    for line in record.read_text(encoding="utf-8").splitlines():
        row = collects.cells(line)
        if line.strip().startswith("|") and re.fullmatch(r"\d+", row[0]) and len(row) != 8:
            raise DefectsError(f"row {row[0]} of {record} has {len(row)} cells, not 8, so it cannot be read: escape a "
                               f"pipe in its disposition as \\|")
    return [why for why in (deferred_problem(row, found) for row in info["rows"]) if why]


def check(root, record=None, out=print):
    """Exit code 0 when every deferred finding of the record names an open register row, else 1. Each line is printed
    through `collect._printable`, since a disposition may quote a reviewer's words."""
    say = out

    def out(line):
        say(collects._printable(line))
    root = pathlib.Path(root).resolve()
    if record is None:
        try:
            branch = dispatches.branch_of(root)
        except dispatches.DispatchError:
            raise DefectsError("the working copy is on no branch, so it has no newest findings record: give --record "
                               "with the one to read")
        record = newest_record(root, branch)
        if record is None and branch_records(root, branch):
            raise DefectsError(f"{branch} has findings records, and none is at a commit HEAD holds, as after a rebase or "
                               f"an amend: give --record with the one to read")
        if record is None:
            out(f"No findings record of {branch} is on this branch's history, so no deferred finding to check.")
            return 0
    else:
        record = pathlib.Path(record)
        record = record if record.is_absolute() else root / record
        if not record.is_file():
            raise DefectsError(f"no findings record at {record}")
    named = record.relative_to(root).as_posix() if record.is_relative_to(root) else str(record)
    found = problems(root, record)
    for why in found:
        out(f"  {why}")
    out(f"{named}: {len(found)} deferred finding{'' if len(found) == 1 else 's'} with no open register row."
        if found else f"{named}: every deferred finding names an open row of the defect register.")
    return 1 if found else 0
