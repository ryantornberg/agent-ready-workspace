"""Collect a review: judge each reviewer from its own transcript, and write the tip's completion record and findings
record. `python3 ws.py review collect`.

Only a dispatched session counts. For each dispatch record at the tip, the collector reads the session's transcript
through its agent tool's adapter (wslib/dispatch.py) and accepts it only when all of these hold:

- the record names a session, its end, and a hash of its transcript then, and the transcript still has that hash;
- the transcript names that session alone, and ran in the worktree the record names, while the record says it ran;
- it holds one person's turn, the prompt, and no other: a resumed or continued session holds two (L0);
- that prompt hashes to the record's prompt hash, and is the record's template filled, for this tip;
- the session ended cleanly, and the dispatch did not stop it at its time limit.

A dimension is complete only on the reply in that transcript, never on the record's copy: it holds every closing line
its template owes (both of architecture's), each once among its last 12 lines that hold text, in any order and with
notes between them allowed; a table of numbered findings, each with a severity and a kind; and, among those closing
lines, "Findings: N" equal to the table's rows. A re-check's reply holds one line per row it was given, in the
template's form, `row 23 | confirmed | evidence`. A dimension with no accepted session is not
complete; it may have had its one retry.

It writes two files, which the edit ledger holds so the author can stage them by name:

- the completion record, docs/records/reviews/completions/<branch>/<tip>.json: each dimension, complete or not and
  why, each session it read, each placeholder's value from the prompt, the round's sessions started, retried and
  not complete, the whole-branch pass, and the earlier rows the re-check confirmed or reopened;
- the findings record, docs/records/reviews/findings/<branch>/<tip>.md, in the form step 10 of the review
  orchestrator gives: the rows of the newest earlier findings record of the branch, carried with their
  dispositions, then this tip's rows, each `open`.

The tip's review is complete only when every dimension is, a whole-branch pass completed (a code dimension over the
merge base to the tip, which the caller cannot name with --base where origin/main or main exists), and the re-check
confirmed or reopened every carried row that needs one: a row whose disposition is not open, declined, deferred or
a duplicate, and that no earlier re-check settled, as the earlier completion records say by the row's content. The
newest earlier findings record is looked for in every branch's folder after the merge base, and in the branch's own
folder at commits a rebase replaced, matched by patch id; a record the newest does not carry stops the collector,
unless --carry names the one to carry. `ws.py dispatch` judges a review reply by `judge` here, so a reply it closes
is one this module counts. Collecting again at the same tip keeps each disposition already written beside a row. It
writes nothing, and refuses, when the tip's completion record says complete and this reading does not, as after an
edit to a template its stored prompts no longer match.
"""
import datetime
import hashlib
import json
import os
import pathlib
import re
import subprocess
import unicodedata

from . import dispatch as dispatches
from . import ledger as ledgers
from .dispatch_template import BLOCK, last_block  # noqa: F401  (BLOCK: the block's size, as tests read it)

COMPLETIONS = "docs/records/reviews/completions"
FINDINGS = "docs/records/reviews/findings"
DIMENSIONS = ("review-dimension", "advisory-dimension")
RECHECK = "review-recheck"
REVIEWED = DIMENSIONS + (RECHECK,)
SEVERITIES = ("blocker", "should-fix", "nit")
KINDS = ("obvious-fix", "decision")
HEADER = "| # | Dimension | Severity | Kind | Where | Finding | Evidence | Disposition |"
SLACK = 5             # seconds: a record's start and end are written to the second
COUNT = re.compile(r"^[\s*_`]*Findings:[\s*_`]*(\d+)\b", re.M)
VERDICTS = ("confirmed", "reopened")
CONFIRMED = "; confirmed by the re-check at "
REOPENED = "; reopened by the re-check at "


class CollectError(dispatches.DispatchError):
    pass


class Refused(Exception):
    """A transcript that does not count, and why."""


# ---------------------------------------------------------------- reading

def cells(line):
    """A table row's cells, split at each pipe that is not escaped."""
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|") and not text.endswith("\\|"):
        text = text[:-1]
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", text)]


def _plain(cell):
    return cell.strip().strip("`*_").strip().lower()


def dimension_of(row):
    """A findings row's dimension, without the ", reopened" each re-check that reopened it added."""
    return re.sub(r"(?:,\s*reopened)+$", "", _plain(row[1]))


def _separator(found):
    return all(re.fullmatch(r":?-{3,}:?", c) for c in found if c) and any(found)


def finding_rows(reply):
    """([(number, severity, kind, where, finding, evidence)], problems): the rows of the reviewer's findings table,
    the table whose header starts with # and names Severity. A line that starts with a pipe outside that table, such
    as a row of a page the reviewer quotes, is not a finding and is not read."""
    rows, problems, seen = [], [], set()
    inside = False
    for line in reply.splitlines():
        if not line.strip().startswith("|"):
            inside = False
            continue
        found = cells(line)
        if _plain(found[0]) == "#" and any(_plain(c) == "severity" for c in found):
            inside = True
            continue
        if not inside or _separator(found):
            continue
        if not re.fullmatch(r"\d+", _plain(found[0])):
            problems.append(f"a line of the findings table that is not a numbered finding: {line.strip()[:60]}")
            continue
        if len(found) != 6:
            problems.append(f"row {found[0]} has {len(found)} cells, not the template's 6")
            continue
        if found[0] in seen:
            problems.append(f"two rows are numbered {found[0]}")
        seen.add(found[0])
        if _plain(found[1]) not in SEVERITIES:
            problems.append(f"row {found[0]}'s severity, {found[1]!r}, is not one of {', '.join(SEVERITIES)}")
        if _plain(found[2]) not in KINDS:
            problems.append(f"row {found[0]}'s kind, {found[2]!r}, is not one of {', '.join(KINDS)}")
        rows.append(tuple(found))
    return rows, problems


def judge(template, values, reply):
    """(complete, why not, rows): a reply judged by the lines its template owes, each once in its last block, by the
    rule every template's reply is judged by (Template.unclosed), and its findings counted by its own Findings: line
    there."""
    if not isinstance(reply, str) or not reply.strip():
        return False, "the transcript holds no reply", []
    why = template.unclosed(values, reply)
    if why:
        return False, f"its reply {why}", []
    if template.name == RECHECK:
        return _judge_recheck(values, reply)
    rows, problems = finding_rows(reply)
    if problems:
        return False, f"its table does not hold: {problems[0]}", []
    counts = COUNT.findall("\n".join(last_block(reply)))
    if not counts:
        return False, "its reply gives no count of findings", []
    if int(counts[-1]) != len(rows):
        return False, f"its reply counts {counts[-1]} findings and its table holds {len(rows)}", []
    return True, None, rows


def recheck_rows(values):
    """{number: the row's line} of the rows a re-check was given, read from its prompt."""
    found = {}
    for line in (values.get("rows") or "").splitlines():
        row = cells(line)
        if line.strip().startswith("|") and row and re.fullmatch(r"\d+", row[0]):
            found[row[0]] = line.strip()
    return found


def _judge_recheck(values, reply):
    """(complete, why not, [(number, verdict, line)]) of a re-check's reply, which gives each row it was sent one line
    in the template's form, `row 23 | confirmed | evidence`.

    A line is a row's when its first field is the row's number alone, with or without the word row. Its second field
    is the verdict: one of the two words and nothing else. Markdown around a field is ignored. The evidence must be
    there, and is never read for a verdict (Q147), so words in it cannot change one. A partial fix written as
    `confirmed`, with "but reopened for the page" in its evidence, is therefore confirmed: that is the reviewer's
    error, since the template says a fault fixed only in part is reopened. A missing, second or malformed line for a
    row refuses the reply.

    Every other line with a bar refuses it too, unless it is a table's header or separator: a line that names a row
    some other way, such as `row 23 (the page) | reopened | ...` or `rows 23 and 24 | reopened | ...`, would
    otherwise go unread beside the row's own line (the review of c7ee452, row 123). An ordered list's number before
    the word row is markdown too."""
    found, sent = {}, recheck_rows(values)
    for line in reply.splitlines():
        text = re.sub(r"^\d+[.)]\s+(?=row\b)", "", line.lstrip(" \t>*_`#-"), flags=re.I)
        if not re.search(r"(?<!\\)\|", text):
            continue
        fields = cells(text)
        number = re.fullmatch(r"(?:row\s+)?(\d+)", _plain(fields[0]))
        if number and str(int(number.group(1))) in sent:        # `row 023` is row 23 (round 2, row 45)
            found.setdefault(str(int(number.group(1))), []).append((fields, line.strip()))
        elif not (number and _in_form(fields)) and not _separator(fields) and not _recheck_header(fields):
            return False, (f"its reply holds a line with a bar that is no row's line in the form row NUMBER | "
                           f"confirmed or reopened | evidence: {line.strip()[:60]}"), []
    verdicts = []
    for number in sent:
        lines = found.get(number, [])
        fields, line = lines[0] if len(lines) == 1 else ([], "")
        if not _in_form(fields):
            return False, (f"its reply does not give row {number} one line in the form "
                           f"row {number} | confirmed or reopened | evidence"), []
        verdicts.append((number, _plain(fields[1]), line))
    if not verdicts:
        return False, "its prompt names no row", []
    return True, None, verdicts


def _in_form(fields):
    """True when a re-check line's fields after its row's number are a verdict word alone and some evidence."""
    return len(fields) >= 3 and _plain(fields[1]) in VERDICTS and bool(_plain(fields[2]))


def _recheck_header(fields):
    """True for a table's header in a re-check's reply, such as `| Row | Verdict | Evidence |`: a field that says
    verdict, and no digit in the first."""
    return any(_plain(field) == "verdict" for field in fields) and not re.search(r"\d", fields[0])


def _stamp(text):
    try:
        moment = datetime.datetime.strptime(text[:19], "%Y-%m-%dT%H:%M:%S")
    except (TypeError, ValueError):
        return None
    return moment.replace(tzinfo=datetime.timezone.utc).timestamp()


def _rows_of(path):
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except ValueError:
            raise Refused("its transcript holds a line that is not JSON")
    return rows


def verify(root, record, expected_tip, adapters, home=None):
    """(the prompt's values, the reply) of a record's transcript, or Refused with why it does not count."""
    adapter = adapters.get(record.get("tool"))
    if adapter is None:
        raise Refused(f"no adapter reads the tool {record.get('tool')!r}")
    if record.get("outcome") == "timed-out":
        raise Refused("the dispatch stopped it at its time limit")
    try:
        template = dispatches.load_template(root, record.get("template"))
    except dispatches.DispatchError as error:
        raise Refused(str(error))
    session, digest = record.get("session"), record.get("transcript_sha256")
    if not session:
        raise Refused("its record names no session")
    if not digest or not record.get("ended"):
        raise Refused("its record holds no end and no hash of its transcript then")
    path = adapter.transcript(session, home)
    if path is None or not path.is_file():
        raise Refused(f"no transcript of the session {session} is on this machine")
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise Refused("its transcript changed after the session ended")
    found = adapter.session(_rows_of(path))
    if found["sessions"] != {session}:
        raise Refused(f"its transcript names the sessions {sorted(found['sessions'])}, not {session} alone")
    if not found["prompts"]:
        raise Refused("its transcript holds no prompt")
    if len(found["prompts"]) > 1:
        raise Refused(f"its transcript holds {len(found['prompts'])} person's turns: a turn after the prompt, as a "
                      f"resumed or continued session has")
    prompt = found["prompts"][0]
    sent = hashlib.sha256(prompt["text"].encode("utf-8")).hexdigest()
    if sent != record.get("prompt_sha256") or \
            hashlib.sha256((record.get("prompt") or "").encode("utf-8")).hexdigest() != sent:
        raise Refused("its first message is not the prompt the dispatch sent")
    values = template.matches(prompt["text"])
    if values is None:
        raise Refused(f"its prompt is not the template {template.name} filled")
    if prompt["text"].split("\n", 1)[0] != f"Tier: {record.get('tier')}":
        raise Refused(f"its prompt's first line does not name the {record.get('tier')} tier")
    if values.get("tip commit") != expected_tip:
        raise Refused(f"its prompt reviews the tip {str(values.get('tip commit'))[:12]}, not {expected_tip[:12]}")
    worktree = record.get("worktree")
    if not worktree or pathlib.PurePath(str(found["cwd"] or "").replace("\\", "/")).name != worktree:
        raise Refused("its transcript did not run in the worktree its dispatch made")
    at, started, ended = _stamp(prompt.get("at")), _stamp(record.get("started")), _stamp(record.get("ended"))
    if None in (at, started, ended) or not started - SLACK <= at <= ended + SLACK:
        raise Refused("its prompt was not sent while its dispatch ran")
    if not found["ended"]:
        raise Refused("its session did not end cleanly")
    return values, found["reply"]


# ---------------------------------------------------------------- git

def _git(root, *args, check=True):
    return dispatches._git(root, *args, check=check)


def gitlink(root, commit, path):
    """The commit a pin at `path` names in `commit`'s tree, or None."""
    done = _git(root, "rev-parse", "--verify", "-q", f"{commit}:{path}", check=False)
    return done.stdout.strip() if done.returncode == 0 else None


def merge_base(root, tip, base=None):
    """The tip's merge base with origin/main, or main. The whole-branch pass is judged from it, so a --base that
    differs from it is refused; --base serves a repository with neither."""
    for target in ("origin/main", "main"):
        done = _git(root, "merge-base", target, tip, check=False)
        if done.returncode == 0 and done.stdout.strip():
            found = done.stdout.strip()
            if base and _git(root, "rev-parse", "--verify", f"{base}^{{commit}}").strip() != found:
                raise CollectError(f"--base {base} is not the tip's merge base with {target}, {found[:12]}: the "
                                   f"whole-branch pass is judged from the merge base, so the caller does not name it")
            return found
    if base:
        return _git(root, "rev-parse", "--verify", f"{base}^{{commit}}").strip()
    raise CollectError("no merge base with origin/main or main; give --base")


def ancestor(root, older, newer):
    return _git(root, "merge-base", "--is-ancestor", older, newer, check=False).returncode == 0


def patch_id(root, base, tip):
    diff = _git(root, "diff", "--ignore-submodules=none", base, tip)
    done = subprocess.run(["git", "-C", str(root), "patch-id", "--stable"], input=diff, capture_output=True,
                          text=True, encoding="utf-8", errors="replace")
    return done.stdout.split()[0] if done.returncode == 0 and done.stdout.split() else "none"


# ---------------------------------------------------------------- findings records

def completion_path(root, branch, tip):
    return pathlib.Path(root) / COMPLETIONS / dispatches.slug(branch) / f"{tip[:12]}.json"


def findings_path(root, branch, tip):
    return pathlib.Path(root) / FINDINGS / dispatches.slug(branch) / f"{tip[:12]}.md"


def read_findings(path):
    """What a findings record holds: the tip it reviews, its patch id, the record it carries, the records it set
    aside, its completion record, and its table's rows."""
    info = {"path": pathlib.Path(path), "tip": None, "patch": None, "carries": None, "completion": None, "rows": [],
            "set_aside": []}
    for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        text = line.strip()
        for key, pattern in (("tip", r"### Review of ([0-9a-f]{7,40})"), ("patch", r"Patch id: (\S+)"),
                             ("carries", r"Carries: (\S+)"), ("completion", r"Completion record: (\S+)")):
            found = re.fullmatch(pattern, text)
            if found:
                info[key] = None if found.group(1) == "none" else found.group(1)
        aside = re.fullmatch(r"Set aside: (.+)", text)
        if aside and aside.group(1).strip() != "none":
            info["set_aside"] = [p.strip() for p in aside.group(1).split(",") if p.strip()]
        row = cells(line)
        if text.startswith("|") and len(row) == 8 and re.fullmatch(r"\d+", row[0]):
            info["rows"].append(row)
    return info


def _span(root, base, tip):
    return set(_git(root, "rev-list", f"{base}..{tip}").split())


def old_names(root, branch):
    """The folder names this branch's own reflog shows it had before a rename: `git branch -m A B` leaves the line
    "Branch: renamed refs/heads/A to refs/heads/B" there (M4 slice L3). A clone with no reflog shows none."""
    done = _git(root, "reflog", "show", "--format=%gs", f"refs/heads/{branch}", "--", check=False)
    found = set()
    for line in done.stdout.splitlines() if done.returncode == 0 else ():
        renamed = re.match(r"Branch: renamed refs/heads/(.+) to refs/heads/(.+)$", line.strip())
        if renamed:
            found.add(dispatches.slug(renamed.group(1)))
    found.discard(dispatches.slug(branch))
    return found


def live_names(root, branch):
    """The folder names of the other branches that exist now, local or on a remote, such as the branch this one is
    stacked on."""
    done = _git(root, "for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes", check=False)
    found = set()
    for ref in done.stdout.split() if done.returncode == 0 else ():
        name = ref[len("refs/heads/"):] if ref.startswith("refs/heads/") else ref.split("/", 3)[-1]
        if name and name != "HEAD" and not ref.endswith("/HEAD"):
            found.add(dispatches.slug(name))
    found.discard(dispatches.slug(branch))
    return found


def _found(root, branch, tip, base, span, at_tip=False):
    """The findings records an earlier round of this branch may have left, and with at_tip the tip's own as well: in
    any branch's folder, each at a commit after the merge base, as the cap counts sessions; and in any branch's
    folder, each at a commit the tip's history does not reach, such as one a rebase or an amend replaced. A record
    in another branch's folder is "optional", carried when the chain reaches it and never asked about otherwise,
    when it is left unplaced, or when its folder names another branch that exists now, as the branch this one is
    stacked on (M4 slice L3): that record is the other branch's review. A folder this branch's reflog shows as its
    own old name is never optional, so a rename and a rewrite cannot drop its rows unasked."""
    own = dispatches.slug(branch)
    renamed, live = old_names(root, branch), None
    found = []
    records = {p.parent.name + "/" + p.stem: p for p in (pathlib.Path(root) / COMPLETIONS).glob("*/*.json")}
    for path in sorted((pathlib.Path(root) / FINDINGS).glob("*/*.md")):
        if path.parent.name + "/" + path.stem not in records:
            raise CollectError(f"{path.relative_to(root).as_posix()} has no completion record beside it, so the "
                               f"commit it reviews cannot be read. Only the collector writes one, and the guards "
                               f"refuse an agent's write there: ask a person to restore it from the commit that "
                               f"added it, or to remove this findings record")
    for key, place in sorted(records.items()):
        # The tip comes from the completion record, which only the collector writes, never from the findings
        # record's header, which the edit tool can change (M4 slice L3, fix round 3).
        try:
            written = json.loads(place.read_text(encoding="utf-8")).get("tip")
        except (OSError, ValueError, AttributeError):
            written = None
        if written == tip and not at_tip:
            continue
        path = pathlib.Path(root) / FINDINGS / f"{key}.md"
        named = path.relative_to(root).as_posix()
        if not isinstance(written, str) or not path.is_file():
            raise CollectError(f"{place.relative_to(root).as_posix()} names no tip, or its findings record {named} "
                               f"is missing. The guards refuse an agent's write there: ask a person to restore it "
                               f"from the commit that added it")
        info = read_findings(path)
        if info["tip"] != written:
            raise CollectError(f"{named}'s line `### Review of` names {str(info['tip'])[:12] or 'no commit'}, but "
                               f"its completion record reviews {written[:12]}; restore the line")
        folder = path.parent.name
        if info["tip"] in span:
            info["at"] = info["tip"]
            if folder != own and folder not in renamed:
                live = live_names(root, branch) if live is None else live
                info["optional"] = folder in live
        elif not ancestor(root, info["tip"], base):
            info["at"], info["optional"] = None, folder != own and folder not in renamed
        else:
            continue
        found.append(info)
    return found


def previous(root, branch, tip, base, carry=None, at_tip=False):
    """(the newest earlier findings record of the branch, the records it carries, newest first, and the records
    `carry` set aside this round); with at_tip, the tip's own record may be the newest, as `defects check` reads it
    (wslib/defects.py). A record at a commit
    the tip's history no longer reaches is placed at the commit whose patch from the merge base has its patch id. It
    fails closed when a record is left that the newest does not carry, so no earlier row is lost: after a rebase
    that changed the patch, `carry` names the record whose rows to carry. An optional record (see `_found`) is never
    left: the newest is chosen from the others first."""
    span = _span(root, base, tip)
    found = _found(root, branch, tip, base, span, at_tip)
    if any(info["at"] is None for info in found):
        patches = {patch_id(root, base, commit): commit for commit in span}
        for info in found:
            if info["at"] is None and info["patch"] not in (None, "none"):
                info["at"] = patches.get(info["patch"])
        found = [info for info in found if info["at"] or not info.get("optional")]
    named = lambda info: info["path"].relative_to(root).as_posix()     # noqa: E731
    by_path = {named(info): info for info in found}
    if carry:
        chosen = by_path.get(pathlib.PurePosixPath(carry.replace("\\", "/")).as_posix())
        if chosen is None:
            raise CollectError(f"--carry {carry} is not an earlier findings record of this branch")
    else:
        placed = [info for info in found if info["at"] and not info.get("optional")] or \
            [info for info in found if info["at"]]
        newest = [info for info in placed if not any(other["at"] != info["at"] and ancestor(
            root, info["at"], other["at"]) for other in placed)]
        if len(newest) > 1 and len({info["at"] for info in newest}) == 1:
            raise CollectError(f"{len(newest)} earlier findings records review the same commit "
                               f"{newest[0]['at'][:12]}: {', '.join(named(info) for info in newest)}, as after a "
                               f"collect under a second branch name. Give --carry with the one whose rows and "
                               f"dispositions to keep; the others are set aside, and the new record's Set aside: line "
                               f"names them")
        if len(newest) > 1:
            raise CollectError(f"the branch has {len(newest)} earlier findings records, none after the others: "
                               f"{', '.join(named(info) for info in newest)}; give --carry with the one to carry")
        chosen = newest[0] if newest else None
    chain, step = [], chosen
    while step is not None and step not in chain:
        chain.append(step)
        step = by_path.get(step["carries"]) if step["carries"] else None
    reviewed = {info["tip"] for info in chain}
    handled = {path for info in chain for path in info["set_aside"]}
    aside = [info for info in found if info not in chain and named(info) not in handled
             and carry and info["tip"] in reviewed]
    left = [info for info in found if info not in chain and named(info) not in handled and info not in aside
            and not info.get("optional")]
    if left:
        raise CollectError(f"the findings record{'s' if len(left) > 1 else ''} "
                           f"{', '.join(named(info) for info in left)} review{'' if len(left) > 1 else 's'} an "
                           f"earlier round of this branch, and the newest earlier record does not carry "
                           f"{'them' if len(left) > 1 else 'it'}, so its rows would be lost, as after a rebase. Give "
                           f"--carry with the newest of them, whose rows this tip's record then carries")
    return (chain[0] if chain else None), chain, [named(info) for info in aside]


SETTLED = re.compile(r"^(open|declined\b.*|deferred\b.*|duplicate of row \d+\b.*)$", re.S)


def rechecked_before(root, chain):
    """The rows an earlier re-check confirmed or reopened, by their content, read from the completion records the
    collector wrote, never from a disposition's text. Each record's completion record is found by its folder and its
    tip, as the collector writes it, never by the record's own Completion record line."""
    done = set()
    for info in chain:
        place = pathlib.Path(root) / COMPLETIONS / info["path"].parent.name / f"{info['tip'][:12]}.json"
        try:
            record = json.loads(place.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for item in record.get("rechecked") or []:
            if isinstance(item, dict) and isinstance(item.get("cells"), list):
                done.add(tuple(item["cells"]))
    return done


def _disposition(row):
    return " ".join(row[7].replace("`", "").replace("*", "").split()).lower()


def state(row, rows, settled=()):
    """A row's state: "open"; "settled", by a disposition of declined or deferred, by a duplicate of a row that is
    settled or to be re-checked, or by an earlier re-check that confirmed or reopened it; or "re-check" for any
    other disposition. rows: {number: row} of the record. A duplicate is followed to the row it names, and is open
    when the chain loops, ends at a missing row, or ends at a row that is open or declined."""
    current, seen = row, {row[0]}
    while True:
        duplicate = re.match(r"duplicate of row (\d+)\b", _disposition(current))
        if not duplicate:
            break
        number = duplicate.group(1)
        if number in seen or number not in rows:
            return "open"
        seen.add(number)
        current = rows[number]
    disposition = _disposition(current)
    if current is not row:
        return "open" if disposition == "open" or disposition.startswith("declined") else "settled"
    if disposition == "open":
        return "open"
    if SETTLED.match(disposition) or tuple(row[:7]) in settled:
        return "settled"
    return "re-check"


RANK = {"nit": 0, "should-fix": 1, "blocker": 2}


def _end(row, rows):
    """The number of the row a duplicate's chain ends at, or None when the chain loops or ends at a missing row."""
    current, seen = row, {row[0]}
    while True:
        duplicate = re.match(r"duplicate of row (\d+)\b", _disposition(current))
        if not duplicate:
            return current[0]
        number = duplicate.group(1)
        if number in seen or number not in rows:
            return None
        seen.add(number)
        current = rows[number]


def grades(rows, reopens=()):
    """{number: rank} of each row, a duplicate counted at the stricter severity (M4 slice L3). The row a duplicate's
    chain ends at takes the stricter of the two grades, and so does each row a re-check reopened it as. reopens:
    (old row, new row) pairs, read from the completion records the collector wrote, never from a disposition's text.
    A severity off the labels ranks as a blocker, so nothing it hides is lost."""
    every = {row[0]: row for row in rows}
    rank = {row[0]: RANK.get(_plain(row[2]), RANK["blocker"]) for row in rows}
    pairs = [(str(old), str(new)) for old, new in reopens if str(old) in every and str(new) in every]
    changed = True
    while changed:
        changed = False
        for row in rows:
            end = _end(row, every)
            if end is not None and rank[end] < rank[row[0]]:
                rank[end], changed = rank[row[0]], True
        for old, new in pairs:
            if rank[new] < rank[old]:
                rank[new], changed = rank[old], True
    return rank


def open_blocking(rows, settled=(), reopens=()):
    """The numbers of the rows still open at a blocking severity, a duplicate at the stricter of the two grades."""
    every = {row[0]: row for row in rows}
    rank = grades(rows, reopens)
    return [int(row[0]) for row in rows if rank[row[0]] >= RANK["blocker"] and state(row, every, settled) == "open"]


def reopened_as(root, chain):
    """(old row, new row) for each row an earlier re-check reopened, read from the chain's completion records."""
    found = []
    for info in chain:
        place = pathlib.Path(root) / COMPLETIONS / info["path"].parent.name / f"{info['tip'][:12]}.json"
        try:
            record = json.loads(place.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for item in record.get("rechecked") or []:
            if isinstance(item, dict) and item.get("new_row"):
                found.append((item.get("row"), item["new_row"]))
    return found


def carried(root, path):
    """The findings record at path, then each earlier record it carries, newest first, as `reopened_as` reads them."""
    chain, seen, place = [], set(), pathlib.Path(path)
    while place not in seen and place.is_file():
        seen.add(place)
        info = read_findings(place)
        chain.append(dict(info, path=place))
        if not info.get("carries"):
            break
        place = pathlib.Path(root) / info["carries"]
    return [info for info in chain if info.get("tip")]


def digest(row):
    """A row's fingerprint: its first seven cells, all but the disposition, which the author writes."""
    text = "\x1f".join(" ".join(str(cell).split()) for cell in row[:7])
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def needs_recheck(row, settled, rows=None):
    """True for a carried row a re-check must read: see `state`."""
    return state(row, rows if rows is not None else {row[0]: row}, settled) == "re-check"


def check_chain(root, chain):
    """Refuse an earlier findings record that differs from what the collector wrote (M4 slice L3, fix round 2): a row
    changed beyond its disposition, such as a blocker lowered to a nit, a row deleted or added, or a `Carries:` or
    `Set aside:` line that is not the completion record's. Each record is read against the completion record beside
    it, which only the collector writes. A record from before L3, whose completion record holds no row fingerprints,
    is read as it is."""
    for info in chain:
        place = pathlib.Path(root) / COMPLETIONS / info["path"].parent.name / f"{info['tip'][:12]}.json"
        named = info["path"].relative_to(root).as_posix()
        try:
            record = json.loads(place.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            raise CollectError(f"{named} has no completion record beside it, so its rows cannot be checked: ask a person to "
                               f"restore it from the commit that added it")
        written = record.get("rows")
        if not isinstance(written, dict):
            continue
        mine = {row[0]: row for row in info["rows"]}
        changed = [n for n, value in written.items() if n not in mine or digest(mine[n]) != value]
        changed += [n for n in mine if n not in written]
        if changed:
            raise CollectError(f"{named} differs from what the collector wrote: row "
                               f"{', '.join(sorted(changed, key=int))} changed, beyond its disposition, or was deleted "
                               f"or added. Restore the row from the commit that added the record; only its "
                               f"disposition is the author's")
        if (info["carries"] or None) != (record.get("earlier_findings") or None) or \
                sorted(info["set_aside"]) != sorted(record.get("set_aside") or []):
            raise CollectError(f"{named}'s Carries: or Set aside: line is not what the collector wrote; restore it")


def _escape(text):
    return re.sub(r"(?<!\\)\|", r"\\|", " ".join(str(text).split()))


def _row(cells_):
    return "| " + " | ".join(cells_) + " |"


# ---------------------------------------------------------------- collect

def _at_tip(root, record, tip):
    where = record.get("repository") or "."
    expected = tip if where == "." else gitlink(root, tip, where)
    return expected, record.get("tip") == expected


def collect(root, base=None, tip=None, branch=None, adapters=None, home=None, out=print, now=None, carry=None):
    """Judge every dispatch record of the branch at the tip, write the completion and findings records, and
    return the completion record."""
    root = pathlib.Path(root).resolve()
    adapters = adapters or dispatches.ADAPTERS
    branch = branch or dispatches.branch_of(root)
    tip = _git(root, "rev-parse", "--verify", f"{tip or 'HEAD'}^{{commit}}").strip()
    base = merge_base(root, tip, base)
    chosen = []
    for record in dispatches.records(root, branch):
        expected, here = _at_tip(root, record, tip)
        if here:
            chosen.append((record, expected))
    if not chosen:
        raise CollectError(f"no dispatch record of {branch} is at the tip {tip[:12]}; run the round first")
    busy = [r["label"] for r, _ in chosen if dispatches.running(r, now)]
    if busy:
        raise CollectError(f"{', '.join(busy)} at {tip[:12]} still has a session running; collect once it ends")

    labels, skipped = {}, []
    for record, expected in chosen:
        if record.get("template") not in REVIEWED:
            skipped.append(f"{record.get('label')} ({record.get('template')})")
            continue
        labels.setdefault(record["label"], []).append((record, expected))

    dimensions, whole, rechecks = [], None, []
    for label, attempts in labels.items():
        attempts.sort(key=lambda pair: pair[0].get("attempt") or 0)
        entry = {"label": label, "template": attempts[0][0]["template"], "complete": False, "why_not": None,
                 "findings": None, "rows": [], "inputs": None, "attempts": []}
        for record, expected in attempts:
            seen = {"record": dispatches._path(root, record).relative_to(root).as_posix(),
                    "attempt": record.get("attempt"), "outcome": record.get("outcome"), "tier": record.get("tier"),
                    "session": record.get("session"), "accepted": False, "complete": False, "why_not": None,
                    "inputs": None}
            entry["attempts"].append(seen)
            template = dispatches.load_template(root, record["template"])
            try:
                values, reply = verify(root, record, expected, adapters, home)
            except Refused as refused:
                seen["why_not"] = str(refused)
                entry["why_not"] = entry["why_not"] or str(refused)
                continue
            seen.update(accepted=True, inputs={k: v for k, v in values.items() if k != "tier"})
            done, why, rows = judge(template, values, reply)
            if not done:
                seen["why_not"] = why
                entry["why_not"] = why
                continue
            seen["complete"] = True
            if entry["complete"]:
                continue
            entry.update(complete=True, why_not=None, inputs={k: v for k, v in values.items() if k != "tier"},
                         dimension=values.get("dimension"), base=values.get("base commit"))
            if template.name == RECHECK:
                rechecks.append((values, rows))
                entry["findings"] = len(rows)
            else:
                entry["found"] = rows
                entry["findings"] = len(rows)
                where = record.get("repository") or "."
                full_base = base if where == "." else gitlink(root, base, where)
                if values.get("dimension") == "code" and values.get("base commit") == full_base and whole is None:
                    whole = label
        if not entry["complete"] and entry["why_not"] is None:
            entry["why_not"] = "no session of it was read"
        dimensions.append(entry)

    # The earlier rows, carried, and the re-check of each one marked fixed.
    earlier, chain, set_aside = previous(root, branch, tip, base, carry)
    check_chain(root, chain)
    carried = [list(row) for row in earlier["rows"]] if earlier else []
    settled = rechecked_before(root, chain)
    covered = {}
    for values, verdicts in rechecks:
        given = recheck_rows(values)
        for number, verdict, line in verdicts:
            covered[tuple(cells(given[number])[:-1])] = (verdict, line)
    numbers = [int(row[0]) for row in carried]
    rows_out, rechecked, not_rechecked = [], [], []
    reopened, annotated = [], set()
    for row in carried:
        if needs_recheck(row, settled, {r[0]: r for r in carried}):
            hit = covered.get(tuple(row[:7]))
            if hit is None:
                not_rechecked.append(int(row[0]))
            else:
                rechecked.append({"row": int(row[0]), "verdict": hit[0], "line": hit[1], "cells": row[:7]})
                annotated.add(row[0])
                if hit[0] == "confirmed":
                    row[7] = f"{row[7]}{CONFIRMED}{tip[:12]}"
                else:
                    reopened.append((row, hit[1]))
        rows_out.append(row)
    following = max(numbers, default=0)
    for row, line in reopened:
        following += 1
        rechecked[[r["row"] for r in rechecked].index(int(row[0]))]["new_row"] = following
        row[7] = f"{row[7]}{REOPENED}{tip[:12]} as row {following}"
        rows_out.append([str(following), f"{row[1]}, reopened", row[2], row[3], row[4], row[5], _escape(line), "open"])
    for entry in dimensions:
        for found in entry.pop("found", []):
            following += 1
            entry["rows"].append(following)
            rows_out.append([str(following), entry["label"], *found[1:], "open"])

    # A disposition already written beside a row at this tip stays when the tip is collected again.
    path_findings = findings_path(root, branch, tip)
    if path_findings.is_file():
        kept = {tuple(row[:7]): row[7] for row in read_findings(path_findings)["rows"]}
        for row in rows_out:
            if row[0] not in annotated and kept.get(tuple(row[:7]), "open") != "open":
                row[7] = kept[tuple(row[:7])]

    reopens = reopened_as(root, chain) + [(item["row"], item["new_row"]) for item in rechecked if item.get("new_row")]
    blocking = open_blocking(rows_out, settled, reopens)
    started = sum(len(attempts) for attempts in labels.values())
    retried = sum(1 for attempts in labels.values() for record, _ in attempts if (record.get("attempt") or 1) > 1)
    not_complete = [e["label"] for e in dimensions if not e["complete"]]
    sessions_not_complete = sum(1 for e in dimensions for seen in e["attempts"] if not seen["complete"])
    missing = list(not_complete)
    if whole is None:
        missing.append("the whole-branch pass")
    if not_rechecked:
        missing.append(f"the re-check of row{'s' if len(not_rechecked) > 1 else ''} "
                       f"{', '.join(str(n) for n in not_rechecked)}")
    delta = next((e["base"] for e in dimensions if e["complete"] and e.get("dimension") == "code"
                  and e["label"] != whole and e.get("base")), None)
    used, (limit_cap, _) = dispatches.used(root, branch, tip), dispatches.cap(root, branch)
    completion = {
        "version": 1, "branch": branch, "tip": tip, "base": base, "range": f"{delta or base}..{tip}",
        "patch_id": patch_id(root, base, tip),
        "collected": (datetime.datetime.fromtimestamp(now, datetime.timezone.utc) if now else
                      datetime.datetime.now(datetime.timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "complete": not missing, "not_complete": missing,
        "sessions": {"started": started, "retried": retried, "not_complete": sessions_not_complete,
                     "branch_used": used, "cap": limit_cap},
        "whole_branch_pass": whole,
        "dimensions": [{k: v for k, v in e.items() if k not in ("dimension", "base")} for e in dimensions],
        "earlier_findings": earlier["path"].relative_to(root).as_posix() if earlier else None,
        "set_aside": set_aside,
        "rechecked": rechecked, "not_rechecked": not_rechecked, "open_blocking_rows": blocking,
        "rows": {row[0]: digest(row) for row in rows_out},
        "skipped": skipped,
        "findings_record": path_findings.relative_to(root).as_posix(),
    }
    if missing and _was_complete(completion_path(root, branch, tip), tip):
        raise CollectError(f"the review of {tip[:12]} is complete in its records, and collecting it again judges it "
                           f"not complete: {', '.join(missing)}. A template edited since the round, such as the "
                           f"re-check's, may no longer match the prompts its sessions were sent; or a session "
                           f"dispatched at this tip since then failed or was refused, and a new round needs a new "
                           f"commit. Nothing was written; the records stand as they are")
    _write(root, completion_path(root, branch, tip), json.dumps(completion, indent=1, ensure_ascii=False) + "\n")
    _write(root, path_findings, findings_text(completion, rows_out, dimensions,
                                              completion_path(root, branch, tip).relative_to(root).as_posix()))
    return completion


def _was_complete(path, tip):
    """True when the completion record at path is the tip's and says its review is complete."""
    try:
        written = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return isinstance(written, dict) and written.get("tip") == tip and written.get("complete") is True


def findings_text(completion, rows, dimensions, completion_file):
    tip, branch = completion["tip"], completion["branch"]
    complete = [e["label"] for e in dimensions if e["complete"]]
    sessions = completion["sessions"]
    lines = ["---", "kind: record", f"last-reviewed: {completion['collected'][:10]}", "---", "",
             f"# Review findings for {branch} at {tip[:12]}", "",
             "The findings `python3 ws.py review collect` read from each reviewer's own transcript, for one reviewed "
             "commit.", "",
             f"### Review of {tip}", "",
             f"Range: {completion['range']}  ",
             f"Patch id: {completion['patch_id']}  ",
             f"Dimensions complete: {', '.join(complete) or 'none'}  "]
    if completion["not_complete"]:
        lines.append(f"Not complete: {', '.join(completion['not_complete'])}  ")
    lines += [f"Sessions: {sessions['started']} started, {sessions['retried']} retried, {sessions['not_complete']} "
              f"not complete; {sessions['branch_used']} of {sessions['cap']} on the branch.  ",
              f"Carries: {completion['earlier_findings'] or 'none'}  ",
              f"Set aside: {', '.join(completion['set_aside']) or 'none'}  ",
              f"Completion record: {completion_file}", "",
              HEADER, "|---|---|---|---|---|---|---|---|"]
    lines += [_row(row) for row in rows]
    if not rows:
        lines += ["", "No findings."]
    return "\n".join(lines) + "\n"


def _write(root, path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    part.write_text(text, encoding="utf-8")
    os.replace(part, path)
    ledgers.record(root, str(path.resolve()))


NITS_SHOWN = 5         # the most nits a round reports to the person; the findings record keeps every row (M4 slice L4)


def shown(rows, completion, reopens=()):
    """(the round's rows to report, the nits left out): this round's own rows, blocking first, then should-fix, then
    at most NITS_SHOWN nits, each dimension's first nit before any dimension's second, as each reviewer ordered them.
    rows: the findings record's rows. A row the re-check reopened counts as this round's. reopens: the (old row, new
    row) pairs of every round, so each row is graded as `review mark` grades it; a row that counts at a stricter grade
    than its own says so in its severity cell."""
    every = {row[0]: row for row in rows}
    order = [str(n) for entry in completion.get("dimensions") or [] for n in entry.get("rows") or []]
    again = [(item["row"], item["new_row"]) for item in completion.get("rechecked") or [] if item.get("new_row")]
    order += [str(new) for _, new in again]
    mine = [every[n] for n in order if n in every]
    rank = grades(rows, list(reopens) + again)
    by_severity = {grade: [row if _plain(row[2]) == grade else [*row[:2], f"{row[2]}, counted as {grade}", *row[3:]]
                           for row in mine if rank[row[0]] == RANK[grade]] for grade in SEVERITIES}
    queues = {}
    for row in by_severity["nit"]:
        queues.setdefault(dimension_of(row), []).append(row)
    nits, depth = [], 0
    while any(len(queue) > depth for queue in queues.values()):
        nits += [queue[depth] for queue in queues.values() if len(queue) > depth]
        depth += 1
    return by_severity["blocker"] + by_severity["should-fix"] + nits[:NITS_SHOWN], nits[NITS_SHOWN:]


def _printable(text):
    """The text with each control or format character but a tab as "?": an escape sequence, a bidirectional control
    or a zero-width character could change what the person reads."""
    return "".join("?" if c != "\t" and unicodedata.category(c) in ("Cc", "Cf") else c for c in text)


def report(completion, out=print, root=None):
    """Print the round to the person. With root, the round's findings too, at most NITS_SHOWN nits of them and a count
    of the rest, read from the findings record the collector wrote. Every line goes through `_printable`, since a
    reviewer's words can be in any of them."""
    say = out

    def out(line):
        say(_printable(line))
    first, last = completion["range"].split("..")
    out(f"Review of {last[:12]} on {completion['branch']}, range {first[:12]}..{last[:12]}:")
    for entry in completion["dimensions"]:
        state = f"complete, {entry['findings']} finding{'' if entry['findings'] == 1 else 's'}" \
            if entry["complete"] else f"not complete: {entry['why_not']}"
        out(f"  {entry['label']}: {state}")
    for item in completion["rechecked"]:
        out(f"  row {item['row']}: {item['verdict']} by the re-check"
            + (f", now row {item['new_row']}" if item.get("new_row") else ""))
    for label in completion["skipped"]:
        out(f"  not collected: {label}, not a review dimension")
    sessions = completion["sessions"]
    out(f"Sessions: {sessions['started']} started, {sessions['retried']} retried, {sessions['not_complete']} not "
        f"complete; {sessions['branch_used']} of {sessions['cap']} on the branch.")
    if root is not None:
        place = pathlib.Path(root) / completion["findings_record"]
        chain = carried(root, place)
        listed, left = shown(chain[0]["rows"], completion, reopened_as(root, chain)) if chain else ([], [])
        if listed:
            out("Findings this round, blocking first:")
        for row in listed:
            out(f"  row {row[0]}, {row[1]}, {row[2]}, {row[3]}, {row[4]}: {row[5]}")
        if left:
            numbers = [row[0] for row in left]
            out(f"  {len(left)} more nit{'' if len(left) == 1 else 's'}, not shown: row"
                f"{'' if len(left) == 1 else 's'} {', '.join(numbers)}, in the findings record.")
    out("Complete." if completion["complete"] else f"Not complete: {', '.join(completion['not_complete'])}.")
    out(f"Wrote {completion['findings_record']} and its completion record.")
