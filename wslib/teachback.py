"""Teach-back: a person explains a change in their own words before they approve or publish it, and a fresh session
grades the explanation. `python3 ws.py teach-back`. M4 slice L5.

A person runs it in a terminal, where no hook runs, so neither their explanation nor their answers pass through an
agent's session. It refuses itself in an agent's session and off a terminal, as `ws.py review cap` does, and the
`person_only` hook refuses an agent's run of it before it starts. `run`:

1. takes the explanation of the change from the merge base with main to HEAD, or of the plan --plan names;
2. dispatches the grader, wslib/templates/teach-back-grader.txt. It grades each decision covered, missed or wrong,
   and asks one question for each gap, `Q<row>:`, and no other;
3. takes the person's answers, and dispatches a second session, teach-back-follow-up.txt, which grades those;
4. writes the teach-back mark when every decision, or every answer, is covered. With a gap left it writes none, and
   the person may try again: each try is a new pair of sessions, `teach-back-N`, and every record is kept.

Each session is judged from its own transcript, bound to its dispatch record as `ws.py review collect` binds a
reviewer's (collect.verify). --small is for a change that passes the size gate: one row, so at most one question.
--skip records a person's skip of such a change with its reason, and starts no session.

The mark is a JSON file beside the review mark, docs/records/reviews/marks/<branch>/<tip>-teach-back.json, where the
guards that protect the review's records protect it. It is not signed. `read` answers `passed`, `skipped` or `none`
for a head, from the head's own tree. The mark counts at its commit, and at a later head as a review mark does: when
every later commit changes only record paths or merges main with no conflict, and the head's change is still the one
explained. A mark edited by hand, copied, or with no graded session behind it reads `none`.
See docs/playbooks/teach-back.md and docs/decisions/0024-teach-back.md.
"""
import json
import os
import pathlib
import re
import sys
import tempfile

from . import collect as collects
from . import dispatch as dispatches
from . import mark as marks

TEMPLATES = ("teach-back-grader", "teach-back-follow-up")
PAGE = "docs/playbooks/teach-back.md"
GRADES = ("covered", "missed", "wrong")
QUESTION = re.compile(r"^[\s*_`-]*Q(\d+)[*_`]*:[*_`]*\s*(\S.*)$", re.M)
LABEL = re.compile(r"teach-back-(\d+)")
SUFFIX = "-teach-back.json"
RECORD = re.compile(re.escape(dispatches.RECORDS) + r"/[a-z0-9-]+/[a-z0-9-]+\.json")
ENDS = ("END OF THE EXPLANATION", "END OF THE ANSWERS")      # the templates' own, after the person's words
BASIS = ("unsigned: written by ws.py teach-back, which a person runs from a terminal; passed is read from the graders' "
         "transcripts, skipped is the person's word")


class TeachBackError(dispatches.DispatchError):
    pass


# ---------------------------------------------------------------- a grader's reply

def judge(name, values, reply):
    """(rows, None), {number: {"what", "grade", "evidence", "question"}} of the reply's table, or (None, why) when the
    reply does not hold together. `ws.py dispatch` closes a reply by this rule, so one that fails gets its retry."""
    rows, inside = {}, False
    for line in (reply or "").splitlines():
        if not line.strip().startswith("|"):
            inside = False
            continue
        cells = collects.cells(line)
        if len(cells) > 2 and (collects._plain(cells[0]), collects._plain(cells[2])) == ("#", "grade"):
            inside = True
        elif inside and not collects._separator(cells):
            number = collects._plain(cells[0])
            grade = collects._plain(cells[2]) if len(cells) > 3 else None
            if not number.isdigit() or number in rows or grade not in GRADES:
                return None, f"row {collects._printable(number)} is not one numbered row graded {', '.join(GRADES)}"
            rows[number] = {"what": cells[1], "grade": grade, "evidence": " | ".join(cells[3:]), "question": None}
    if not rows:
        return None, "it holds no graded row"
    if name == TEMPLATES[1]:
        if sorted(rows) != sorted(number for number, _ in QUESTION.findall(values.get("questions") or "")):
            return None, "it does not grade each question once, by its number"
        return rows, None
    if values.get("size") == "small" and len(rows) != 1:
        return None, f"a small change gets one row, and it holds {len(rows)}"
    asked = QUESTION.findall(reply)
    if sorted(number for number, _ in asked) != sorted(_gaps(rows)):
        return None, "it does not ask one question for each gap, by its row's number, and no other"
    for number, text in asked:
        rows[number]["question"] = text.strip()
    return rows, None


def _gaps(rows):
    return [number for number, row in rows.items() if row["grade"] != "covered"]


def _questions(rows):
    return "\n".join(f"Q{number}: {rows[number]['question']}" for number in _gaps(rows))


# ---------------------------------------------------------------- reading the mark

def mark_path(branch, tip):
    return marks.mark_path(branch, tip)[:-len(".json")] + SUFFIX


def verify(repo, source, path, mark):
    """Why this mark does not stand, or None."""
    if not isinstance(mark, dict) or mark.get("version") != 1 or mark.get("answer") not in ("passed", "skipped") or \
            not all(isinstance(mark.get(key), str) for key in ("branch", "tip", "base", "fingerprint")) or \
            not (marks.SHA.fullmatch(mark["tip"]) and marks.SHA.fullmatch(mark["base"])):
        return "it is not a teach-back mark this engine reads"
    if path != mark_path(mark["branch"], mark["tip"]):
        return f"it is not where the mark of {mark['branch']} at {mark['tip'][:12]} is kept"
    try:
        if marks.fingerprint(repo, mark["base"], mark["tip"]) != mark["fingerprint"]:
            return "its fingerprint does not match the change it names"
    except dispatches.DispatchError:
        return "it names a commit this clone does not hold"
    if mark["answer"] == "skipped":
        return None if mark.get("reason") else "it is a skip with no reason"
    sessions = mark.get("sessions")
    if not isinstance(sessions, list) or not 1 <= len(sessions) <= 2:
        return "no graded session is behind it"
    rows, first, number = None, None, None
    for name, named in zip(TEMPLATES, sessions):
        if not RECORD.fullmatch(named["record"]):
            return f"{named['record']} is not where a dispatch record is kept"
        text = source.read(named["record"])
        if text is None or marks.text_hash(text) != named.get("sha256"):
            return "a dispatch record it names is missing or is not the one it was written from"
        record = json.loads(text)
        if named["record"] != dispatches._path("", dict(record, branch=mark["branch"])).as_posix():
            return f"{named['record']} is not where the dispatch record it holds is kept"
        inputs = record["inputs"]
        number = number or LABEL.fullmatch(record["label"])
        wanted = number and number.group(0) + ("" if first is None else "-follow-up")
        if (record["template"], record["label"], record["outcome"]) != (name, wanted, dispatches.CLOSED):
            return f"its session {named['record']} was not started by ws.py teach-back, or did not close"
        if (record["tip"], inputs["base commit"], inputs["plan"]) != (mark["tip"], mark["base"],
                                                                       mark.get("plan") or "none"):
            return f"its session {named['record']} graded another change"
        if first and (inputs["questions"], inputs["explanation"]) != (_questions(rows), first["explanation"]):
            return "its second session was given other questions or another explanation than the first"
        rows, why = judge(name, inputs, record["reply"])
        if why:
            return f"its session {named['record']} does not hold: {why}"
        first = first or inputs
    return "its last session leaves a gap" if _gaps(rows) else None


def status(repo, head, source=None, main=None, only=None):
    """{"answer", "why", "mark", "path"} of the teach-back at head: `passed`, `skipped` or `none`. source: where the
    records are read, head's tree by default. main: the commit the change is taken against, by default the one the
    review mark's reader takes. only: the one mark to read, by its path."""
    named, head = head, marks._rev(repo, head)
    if head is None:
        raise TeachBackError(f"{named} is not a commit this clone holds")
    source, main = source or marks.Source(repo, head), marks.main_ref(repo, main)
    base = marks.merge_base(repo, main, head)
    if base is None:
        return {"answer": "none", "mark": None, "path": None,
                "why": f"{head[:12]} has no merge base with main, so the change is unknown"}
    history = marks._history(repo, head, main)
    skipped, reasons = None, []
    paths = [path for path in source.files(marks.MARKS) if path.endswith(SUFFIX) and only in (None, path)]
    source.fetch(paths)
    for path in paths:
        try:
            mark = json.loads(source.read(path) or "")
            if mark["tip"] not in history["parents"] and mark["tip"] != head:
                continue                    # another change's, such as a plan's explained before this branch
            why = verify(repo, source, path, mark)
        except (ValueError, KeyError, TypeError, AttributeError):
            why = "it, or a record it names, is not one this engine wrote"
        if why is None:
            stands, said = marks.walk(repo, mark["tip"], head, main, history)
            why = None if stands else said
        if why is None and marks.fingerprint(repo, base, head) != mark["fingerprint"]:
            why = "the change at the head is not the one that was explained"
        if why:
            reasons.append(f"{path} does not stand: {why}")
            continue
        found = {"answer": mark["answer"], "why": f"{path}: {said}", "mark": mark, "path": path}
        if mark["answer"] == "passed":
            return found
        skipped = found
    return skipped or {"answer": "none", "mark": None, "path": None, "why": "; ".join(reasons) or
                       f"no teach-back mark is at {head[:12]}: a person runs `python3 ws.py teach-back` from a terminal"}


def read(repo, head, main=None):
    """(answer, why) at head, as the merge policy's gate asks it (M4 slice L6): only `passed` lets an agent publish."""
    found = status(repo, head, main=main)
    return found["answer"], found["why"]


# ---------------------------------------------------------------- the command

def _typed(ask, out, prompt):
    """What the person types after the prompt: every line up to one that holds a full stop alone."""
    out(f"\n{prompt}\nEnd with a line that holds only a full stop.")
    lines = []
    while True:
        try:
            line = ask("> ")
        except EOFError:
            break
        if line.strip() == ".":
            break
        if line.strip() in ENDS:
            out("That line marks the end of your words for the grader, so it is left out.")
            continue
        lines.append(line)
    return "\n".join(lines).strip()


def _session(root, branch, tip, base, name, label, inputs, scratch, adapter):
    """(the dispatch record, its graded rows) of one session, judged from its transcript. inputs: each placeholder's
    value; a text is written to a file first, since the dispatch takes a text only from a file."""
    raw = {"base commit": base, "tip commit": tip}
    for key, value in inputs.items():
        if key in ("explanation", "questions", "answers"):
            place = pathlib.Path(scratch) / f"{key}.txt"
            place.write_text(value, encoding="utf-8", errors="replace")
            value = str(place)
        raw[key] = value
    for _ in range(2):                 # one retry, as a review round gives a reply with no closed report
        record = dispatches.dispatch(root, name, "driver", raw, label=label, base=base, branch=branch, adapter=adapter)
        if record["outcome"] != "no-closed-report":
            break
    where = dispatches._path(root, record).relative_to(root).as_posix()
    if record["outcome"] != dispatches.CLOSED:
        raise TeachBackError(f"no mark is written: the grader's session ended {record['outcome']}; see {where}, "
                             f"which holds your words too")
    adapters = {adapter.name: adapter} if adapter else dispatches.ADAPTERS
    try:
        _, reply = collects.verify(root, record, tip, adapters)
    except collects.Refused as error:
        raise TeachBackError(f"no mark is written: the grader's session {where} does not count: {error}")
    rows, why = judge(name, record["inputs"], reply)
    # The record's reply names no home folder. A reader has it alone, so its questions are the ones asked and sent on.
    kept, unkept = judge(name, record["inputs"], record["reply"])
    if why or unkept:
        raise TeachBackError(f"no mark is written: the grader's reply in {where} does not hold: {why or unkept}")
    if [(n, row["grade"]) for n, row in rows.items()] != [(n, row["grade"]) for n, row in kept.items()]:
        raise TeachBackError(f"no mark is written: {where} holds other grades than its transcript")
    return record, kept


def _grade(root, branch, tip, base, plan, small, ask, out, adapter):
    """(the dispatch records, the rows that decide) of one try."""
    explanation = _typed(ask, out, "In a sentence or two: what does this change do, and why?" if small else
                         "Explain it in your own words: what it does, why, and each decision it makes.")
    if not explanation:
        raise TeachBackError("nothing was typed, so nothing is graded and no mark is written")
    tries = [LABEL.match(r.get("label") or "") for r in dispatches.all_records(root) if r.get("tip") == tip]
    label = f"teach-back-{1 + max((int(m.group(1)) for m in tries if m), default=0)}"
    given = {"explanation": explanation, "plan": plan or "none"}
    with tempfile.TemporaryDirectory(prefix="ws-teach-back-") as scratch:
        out("\nA fresh session grades it now. That usually takes a few minutes; a session is stopped at 30.")
        record, rows = _session(root, branch, tip, base, TEMPLATES[0], label,
                                dict(given, size="small" if small else "full"), scratch, adapter)
        if not _gaps(rows):
            return [record], rows
        answers = [f"Q{number}: " + (_typed(ask, out, rows[number]["question"]) or "(no answer)")
                   for number in _gaps(rows)]
        out("\nA second fresh session grades your answers now.")
        second, graded = _session(root, branch, tip, base, TEMPLATES[1], f"{label}-follow-up",
                                  dict(given, questions=_questions(rows), answers="\n\n".join(answers)), scratch,
                                  adapter)
        return [record, second], graded


def run(root, plan=None, small=False, skip=False, ask=input, adapter=None, out=print):
    """One teach-back at HEAD: 0 when a mark is written, 1 when a gap is left. ask and adapter: a test's stand-ins for
    the terminal and the agent tool. Every line is printed through `collect._printable`, since a grader's words can be
    in any of them, and it read a change an agent may have written."""
    say = out

    def out(text):
        say("\n".join(collects._printable(line) for line in text.split("\n")))
    root = pathlib.Path(root).resolve()
    branch, tip = dispatches.branch_of(root), marks._rev(root, "HEAD")
    base, path = marks.merge_base(root, marks.main_ref(root), tip), mark_path(branch, tip)
    if base is None:
        raise TeachBackError("HEAD has no merge base with main, so the change is unknown")
    plan = dispatches._relative(plan, "plan") if plan else None
    if plan and marks.Source(root, tip).read(plan) is None:
        raise TeachBackError(f"the commit {tip[:12]} holds no {plan}: commit the plan first")
    changed = [path for path in marks.changed(root, base, tip) if not marks.left_out(path)]
    if not changed and not plan:
        raise TeachBackError("the branch changes nothing but plans and records, so name the plan with --plan PATH")
    # A commit holds one mark, so a pass there is never written over. With no plan, the change that passed is the same
    # one. A plan may have been edited since its pass, and a branch may hold several, so a plan is always graded.
    if status(root, tip, marks.Source(root), only=path)["answer"] == "passed":
        raise TeachBackError(f"{path} holds a pass at this commit: commit that mark and its records. To explain a plan "
                             f"after that, run this again")
    found = None if plan else status(root, tip, marks.Source(root))
    if found and found["answer"] == "passed":
        raise TeachBackError(f"{tip[:12]} already reads passed, from {found['path']}")
    out(f"Teach-back on {branch} at {tip[:12]}: {len(changed)} changed file{'' if len(changed) == 1 else 's'}"
        + (f", and the plan {plan}" if plan else "") + ". Uncommitted edits are not part of it.\n"
        "What you type is kept in the review's records, which are committed: write nothing private.")
    reason, records = None, []
    if skip:
        reason = _typed(ask, out, f"Why does this change need no teach-back? A skip is for a change that passes the "
                                  f"size gate, docs/size-the-work.md. See {PAGE}.")
        if not reason:
            raise TeachBackError("nothing was typed, and a skip needs its reason, so no mark is written")
    else:
        records, rows = _grade(root, branch, tip, base, plan, small, ask, out, adapter)
        if _gaps(rows):
            out("\nNot passed: no mark is written. Read these again in the change, then run it again:")
            for number in _gaps(rows):
                row = rows[number]
                out(f"  {number}. {row['what']}: {row['grade']}. {row['evidence']}")
            return 1
    names = [dispatches._path(root, record).relative_to(root).as_posix() for record in records]
    mark = {"version": 1, "answer": "skipped" if skip else "passed", "reason": reason, "branch": branch, "tip": tip,
            "base": base, "fingerprint": marks.fingerprint(root, base, tip), "plan": plan,
            "sessions": [{"record": name, "sha256": marks.text_hash((root / name).read_text(encoding="utf-8"))}
                         for name in names],
            "marked": dispatches._now(), "basis": BASIS}
    why = verify(root, marks.Source(root), path, mark)
    if why:
        raise TeachBackError(f"no mark is written, since it would not stand: {why}")
    collects._write(root, root / path, json.dumps(mark, indent=1, ensure_ascii=False) + "\n")
    out(f"\nRecorded as {mark['answer']} at {tip[:12]}. Commit these by name and push, or ask your agent to:")
    for name in [path, *names]:
        out(f"  {name}")
    return 0


def command(root, args):
    from . import review as reviews
    refused = reviews.not_a_person(sys.stdin, os.environ, "explains a change back")
    if refused:
        raise TeachBackError(refused)
    try:
        import readline  # noqa: F401  (input() then takes a pasted line past the terminal's own limit, 1,024 on macOS)
    except ImportError:
        pass
    try:
        return run(root, plan=args.plan, small=args.small, skip=args.skip)
    except KeyboardInterrupt:
        raise TeachBackError("stopped, so no mark is written")
