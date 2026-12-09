"""The defect register's cross-check: `python3 ws.py defects check`. M4 slice L4.

A review finding the author defers names an open row of the defect register, docs/records/defects.md, by quoting
that row's Where cell, such as: deferred: defect register row "wslib/merge.py, ready". The register has no row
numbers, and a row keeps its Where cell when it moves from the open table to the closed one, so the quote finds it
in either table. Backticks and runs of spaces are ignored on both sides, and a Where cell that holds quotes of its own,
such as a heading's name, is quoted whole.

`check` reads the newest findings record of the branch checked out, found as the collector finds the record a round
carries, or the one --record names, and fails each deferred finding whose register row is closed or missing.
`review mark` refuses on the same rule, and asks some deferrals for a basis as well (wslib/mark.py). Both read the
register as HEAD holds it, so a row counts once it is committed.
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


QUOTES = (('"', '"'), ("\u201c", "\u201d"))     # straight and curly double quotes


def quoted(disposition, cells):
    """The cells the disposition quotes whole, in straight or curly double quotes. A cell is looked for as it is, so
    one that holds quotes of its own, such as a heading's name, is still found."""
    text = plain(disposition)
    return [cell for cell in cells if any(f"{left}{cell}{right}" in text for left, right in QUOTES)]


def unquoted(disposition, cells):
    """The disposition, plain, with each of the cells it quotes whole taken out, as `quoted` finds them, the longest
    first, so a cell inside another is not taken out of it (the follow-up's review, round 2, row 44)."""
    text = plain(disposition)
    for cell in sorted(quoted(text, cells), key=len, reverse=True):
        for left, right in QUOTES:
            text = text.replace(f"{left}{cell}{right}", "")
    return text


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


def newest_record(root, branch):
    """The branch's newest findings record, found as the collector finds the one a round carries
    (`collect.previous`), or None when the branch has none after its merge base with main. It reads every branch's
    folder, so a record left under the branch's old name counts, and places a record whose commit an amend or a
    rebase replaced by its patch id. A record that is neither the newest nor carried by it, such as the newest
    round's after its commit was amended with another patch, makes the newest unknown: the check then asks for
    --record rather than read an older one (the review of c7ee452, rows 106, 130 and 131)."""
    root = pathlib.Path(root)
    try:
        head = collects._git(root, "rev-parse", "--verify", "HEAD^{commit}").strip()
        newest, _, _ = collects.previous(root, branch, head, collects.merge_base(root, head), at_tip=True)
    except (collects.CollectError, dispatches.DispatchError) as error:
        raise DefectsError(f"which findings record of {branch} is the newest cannot be told: {error}. That remedy is "
                           f"the collector's: this check takes neither --base nor --carry, so give --record with the "
                           f"record to read")
    return newest["path"] if newest else None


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
        if record is None:
            out(f"No findings record of {branch} is on this branch's history after its merge base with main, so no "
                f"deferred finding to check.")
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
