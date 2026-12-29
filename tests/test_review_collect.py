"""M4 slice L2: the completion record. Criteria 35 and 36. See wslib/collect.py and the adapters in wslib/dispatch.py.

No agent runs here. The adapters read session transcripts as each agent tool wrote them, trimmed
(tests/records/review-transcripts.json): Claude Code's and Codex's transcripts of L1's two smoke dispatches, and L0's
sessions that were resumed or killed. A collect test builds each reviewer's transcript from those recorded rows, with
the prompt, the reply and the session swapped in, and writes it where the agent tool would, under a home folder of its
own. One test runs `ws.py dispatch` end to end with a stand-in agent tool that writes such a transcript.

Run: python3 -m unittest tests.test_review_collect -b
"""
import argparse
import copy
import hashlib
import io
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
import unittest.mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from wslib import collect as c  # noqa: E402
from wslib import dispatch as d  # noqa: E402
from wslib import ledger as ledgers  # noqa: E402
from wslib import review as r  # noqa: E402
from tests.test_dispatch import Workspace  # noqa: E402

TRANSCRIPTS = json.loads((ROOT / "tests/records/review-transcripts.json").read_text(encoding="utf-8"))
STREAMS = json.loads((ROOT / "tests/records/dispatch-outputs.json").read_text(encoding="utf-8"))
STARTED, SENT, ENDED = "2026-11-28T20:10:40Z", "2026-11-28T20:10:46.767Z", "2026-11-28T20:11:30Z"


def _tail(rows, after):
    """The rows after the first one `after` picks: a resumed session's second turn."""
    index = next(i for i, row in enumerate(rows) if after(row))
    return rows[index + 1:]


def claude_rows(prompt, reply, session, cwd, at=SENT, resumed=False):
    rows = copy.deepcopy(TRANSCRIPTS["claude-code"]["clean"])
    if resumed:
        rows += copy.deepcopy(_tail(TRANSCRIPTS["claude-code"]["resumed"], lambda row: row["type"] == "cost-state"))
    for row in rows:
        if "sessionId" in row:
            row["sessionId"] = session
    first = next(row for row in rows if row["type"] == "user" and isinstance(row["message"]["content"], str))
    first.update(cwd=cwd, timestamp=at)
    first["message"]["content"] = prompt
    answer = [row for row in rows if row["type"] == "assistant"][-1 if not resumed else 1]
    answer["message"]["content"] = [{"type": "text", "text": reply}]
    return rows


def codex_rows(prompt, reply, session, cwd, at=SENT, resumed=False):
    rows = copy.deepcopy(TRANSCRIPTS["codex"]["clean"])
    if resumed:
        second = TRANSCRIPTS["codex"]["resumed"]
        rows += copy.deepcopy(_tail(second, lambda row: row["payload"].get("type") == "task_complete"))
    for row in rows:
        payload = row["payload"]
        if row["type"] == "session_meta":
            payload.update(id=session, cwd=cwd)
        if payload.get("thread_id"):
            payload["thread_id"] = session
    users = [row for row in rows if row["payload"].get("item", {}).get("type") == "UserMessage"]
    users[0]["timestamp"] = at
    users[0]["payload"]["item"]["content"] = [{"type": "text", "text": prompt}]
    agents = [row for row in rows if row["payload"].get("item", {}).get("type") == "AgentMessage"]
    agents[1]["payload"]["item"]["content"] = [{"type": "Text", "text": reply}]
    return rows


REPLY = ("| # | Severity | Kind | Where | Finding | Evidence |\n|---|---|---|---|---|---|\n"
         "| 1 | should-fix | obvious-fix | calc.py:2 | add has no test | read calc.py, verified |\n\n"
         "Findings: 1\nDimension complete: {dimension}")
NONE = "| # | Severity | Kind | Where | Finding | Evidence |\n|---|---|---|---|---|---|\n\nFindings: 0\n" \
       "Dimension complete: {dimension}"


class Collecting(Workspace):
    """A workspace with dispatch records and their transcripts written as a dispatch and an agent tool leave them."""

    def setUp(self):
        super().setUp()
        self.home = self.scratch / "home"
        self.count = 0

    def values(self, dimension="code", base=None, tip=None, tier="driver"):
        return {"dimension": dimension, "guide": r.GUIDES.get(dimension, "none"), "base commit": base or self.base,
                "tip commit": tip or self.tip, "request text": "Fix the sum.", "plan": "none", "path": "fix",
                "reuse line": "none", "tier": tier}

    def session(self, label="code", template="review-dimension", values=None, reply=None, tool="claude-code",
                attempt=1, outcome="closed", record_tip=None, resumed=False, at=SENT, worktree=None, repository=".",
                prompt=None, whole_branch=False, killed=False, branch="work"):
        """Write one dispatch record and its session's transcript; return the record."""
        values = values or self.values(label)
        sent = d.load_template(self.root, template).fill(values)
        reply = (reply if reply is not None else REPLY).replace("{dimension}", values.get("dimension") or "")
        self.count += 1
        session = f"0000000{self.count}-aaaa-4bbb-8ccc-{label.replace(' ', '')[:6]:>06}{attempt:06d}"
        tip = record_tip or values["tip commit"]
        name = f"dispatch-{tip[:12]}-{d.slug(label)}-{self.count}-1"
        cwd = f"/tmp/ws/.claude/worktrees/{worktree or name}"
        rows = (claude_rows if tool == "claude-code" else codex_rows)(prompt or sent, reply, session, cwd, at, resumed)
        if killed:      # cut before the tool's end marker, as a session stopped mid-turn leaves its file (L0)
            rows = [row for row in rows
                    if row["type"] != "cost-state" and (row.get("payload") or {}).get("type") != "task_complete"]
        if tool == "claude-code":
            path = self.home / ".claude" / "projects" / "-tmp-ws" / f"{session}.jsonl"
        else:
            path = self.home / ".codex" / "sessions" / "2026" / "11" / "28" / f"rollout-2026-11-28T20-10-40-{session}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        record = {"version": 1, "template": template, "label": label, "branch": branch, "tip": tip, "base": None,
                  "repository": repository, "worktree": name, "round": None, "tier": values["tier"], "model": "opus",
                  "effort": "high", "tool": tool, "attempt": attempt, "counts": True, "whole_branch": whole_branch,
                  "inputs": {k: v for k, v in values.items() if k != "tier"}, "prompt": sent,
                  "prompt_sha256": hashlib.sha256(sent.encode("utf-8")).hexdigest(), "session": session,
                  "started": STARTED, "limit_seconds": d.LIMIT, "ended": ENDED, "duration_seconds": 50.0,
                  "outcome": outcome, "reply": reply, "usage": None,
                  "transcript_sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "writes": [],
                  "reported_model": "opus", "owner": {"pid": 1, "host": "x"}}
        d._write(self.root, record)
        self.transcript = path
        return record

    def collect(self, **kw):
        return c.collect(self.root, home=self.home, adapters=d.ADAPTERS, **kw)

    def dimension(self, completion, label):
        return next(e for e in completion["dimensions"] if e["label"] == label)

    def findings(self, completion):
        return (self.root / completion["findings_record"]).read_text(encoding="utf-8")

    def first_round(self, disposition="fixed: tests.test_calc"):
        """A review at the tip with one finding, the record's row then given `disposition`, and one more commit."""
        self.session()
        first = self.collect()
        self.earlier = self.root / first["findings_record"]
        self.dispose(disposition)
        self.first = self.tip
        self.commit("calc.py", "def add(a, b):\n    return b + a\n")
        self.tip = self.head()

    def paired(self, path):
        """Write the completion record a collect writes beside a findings record a test wrote by hand: the
        collector reads an earlier record's tip from it (M4 slice L3, fix round 3)."""
        info = c.read_findings(path)
        place = c.completion_path(self.root, path.parent.name, info["tip"])
        place.parent.mkdir(parents=True, exist_ok=True)
        place.write_text(json.dumps({"tip": info["tip"], "rows": {r[0]: c.digest(r) for r in info["rows"]},
                                     "earlier_findings": info["carries"], "set_aside": info["set_aside"]}),
                         encoding="utf-8")

    def as_collected(self, path):
        """Write the completion record beside a findings record as the collector would have, after a test edited a
        row's cells: the row fingerprints follow the record (fix round 2 of M4 slice L3 checks them)."""
        info = c.read_findings(path)
        place = c.completion_path(self.root, path.parent.name, info["tip"])
        record = json.loads(place.read_text(encoding="utf-8"))
        record["rows"] = {row[0]: c.digest(row) for row in info["rows"]}
        place.write_text(json.dumps(record), encoding="utf-8")

    def dispose(self, disposition, path=None):
        """Write the disposition of the first row of a findings record, as an author does."""
        path = path or self.earlier
        lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
        index = next(i for i, line in enumerate(lines) if line.startswith("| 1 |"))
        lines[index] = lines[index][:lines[index].rstrip("|\n ").rindex("|")] + f"| {disposition} |\n"
        path.write_text("".join(lines), encoding="utf-8")


class TranscriptTests(unittest.TestCase):
    """The adapters read a session's transcript file, as each tool wrote it (L0)."""

    def test_claude_code_s_transcript_holds_one_prompt_its_reply_and_a_clean_end(self):
        found = d.ClaudeCode().session(TRANSCRIPTS["claude-code"]["clean"])
        self.assertEqual([p["text"] for p in found["prompts"]], [STREAMS["prompt"]])
        result = next(e for e in STREAMS["claude-code"]["clean"] if e["type"] == "result")
        self.assertEqual(found["reply"], result["result"])
        self.assertEqual(found["sessions"], {result["session_id"]})
        self.assertTrue(found["ended"])
        self.assertEqual(found["cwd"], "/tmp/review")

    def test_a_tool_result_and_the_tool_s_own_rows_are_not_a_person_s_turn(self):
        rows = TRANSCRIPTS["claude-code"]["clean"]
        self.assertTrue(any(row["type"] == "user" and isinstance(row["message"]["content"], list) for row in rows))
        self.assertTrue(any(row["type"] == "attachment" for row in rows))
        self.assertEqual(len(d.ClaudeCode().session(rows)["prompts"]), 1)
        meta = copy.deepcopy(rows) + [{"type": "user", "isMeta": True, "sessionId": rows[0]["sessionId"],
                                       "message": {"role": "user", "content": "harness text"}}]
        self.assertEqual(len(d.ClaudeCode().session(meta)["prompts"]), 1)

    def test_a_resumed_session_holds_a_second_prompt_in_either_tool(self):
        self.assertEqual(len(d.ClaudeCode().session(TRANSCRIPTS["claude-code"]["resumed"])["prompts"]), 2)
        self.assertEqual(len(d.Codex().session(TRANSCRIPTS["codex"]["resumed"])["prompts"]), 2)

    def test_a_killed_session_has_no_clean_end_in_either_tool(self):
        self.assertFalse(d.ClaudeCode().session(TRANSCRIPTS["claude-code"]["killed"])["ended"])
        self.assertFalse(d.Codex().session(TRANSCRIPTS["codex"]["killed"])["ended"])

    def test_codex_s_rollout_holds_one_prompt_its_reply_and_a_clean_end(self):
        found = d.Codex().session(TRANSCRIPTS["codex"]["clean"])
        self.assertEqual([p["text"] for p in found["prompts"]], [STREAMS["prompt"]])
        thread = next(e for e in STREAMS["codex"]["clean"] if e["type"] == "thread.started")["thread_id"]
        self.assertEqual(found["sessions"], {thread})
        self.assertTrue(found["reply"].endswith("Dimension complete: code"))
        self.assertTrue(found["ended"])


class OnlyADispatchedSessionTests(Collecting):
    """Only a dispatched session counts, bound to its record by its prompt, session, worktree, time and hash."""

    def test_a_dispatched_session_counts_and_both_records_are_written(self):
        self.session()
        completion = self.collect()
        self.assertTrue(completion["complete"], completion["not_complete"])
        self.assertEqual(completion["whole_branch_pass"], "code")
        entry = self.dimension(completion, "code")
        self.assertEqual((entry["findings"], entry["rows"]), (1, [1]))
        self.assertEqual(entry["inputs"]["request text"], "Fix the sum.")
        text = self.findings(completion)
        self.assertIn(f"### Review of {self.tip}", text)
        self.assertIn(f"Range: {self.base}..{self.tip}", text)
        self.assertIn("| 1 | code | should-fix | obvious-fix | calc.py:2 | add has no test | read calc.py, verified | open |",
                      text)
        self.assertNotIn("Not complete:", text)
        held = {pathlib.Path(p[0]).name for p in ledgers.entries(ledgers.git_dir(self.root))}
        self.assertIn(f"{self.tip[:12]}.json", held)
        self.assertIn(f"{self.tip[:12]}.md", held)

    def test_a_session_briefed_by_hand_does_not_count(self):
        self.session(prompt="Tier: driver\n\nPlease review calc.py; I changed add to fix the sum.")
        entry = self.dimension(self.collect(), "code")
        self.assertFalse(entry["complete"])
        self.assertIn("not the prompt the dispatch sent", entry["why_not"])

    def test_a_transcript_no_record_names_is_not_read(self):
        self.session()
        stray = self.transcript.with_name("ffffffff-0000-4000-8000-000000000000.jsonl")
        stray.write_text(self.transcript.read_text(encoding="utf-8"), encoding="utf-8")
        completion = self.collect()
        self.assertEqual([e["label"] for e in completion["dimensions"]], ["code"])
        self.assertEqual(completion["sessions"]["started"], 1)

    def test_a_transcript_of_another_session_does_not_count(self):
        record = self.session()
        rows = [json.loads(line) for line in self.transcript.read_text(encoding="utf-8").splitlines()]
        for row in rows:
            if "sessionId" in row:
                row["sessionId"] = "another"
        self.transcript.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        record["transcript_sha256"] = hashlib.sha256(self.transcript.read_bytes()).hexdigest()
        d._write(self.root, record)
        self.assertIn("names the sessions", self.dimension(self.collect(), "code")["why_not"])

    def test_a_resumed_session_does_not_count_in_either_tool(self):
        self.session(resumed=True)
        self.session("security", values=self.values("security"), tool="codex", resumed=True)
        completion = self.collect()
        for label in ("code", "security"):
            self.assertIn("person's turns", self.dimension(completion, label)["why_not"])
        self.assertFalse(completion["complete"])

    def test_a_transcript_changed_after_its_end_does_not_count(self):
        self.session()
        with self.transcript.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps({"type": "attachment", "attachment": {"type": "date"}}) + "\n")
        self.assertIn("changed after the session ended", self.dimension(self.collect(), "code")["why_not"])

    def test_a_record_with_no_transcript_hash_does_not_count(self):
        record = self.session()
        record["transcript_sha256"] = None
        d._write(self.root, record)
        self.assertIn("no end and no hash", self.dimension(self.collect(), "code")["why_not"])

    def test_a_prompt_for_another_tip_does_not_count_here(self):
        self.session(values=self.values(tip=self.base), record_tip=self.tip)
        self.assertIn("reviews the tip", self.dimension(self.collect(), "code")["why_not"])

    def test_a_session_in_another_folder_or_at_another_time_does_not_count(self):
        self.session(worktree="my-own-folder")
        self.session("security", values=self.values("security"), at="2026-11-28T21:00:00.000Z")
        completion = self.collect()
        self.assertIn("worktree its dispatch made", self.dimension(completion, "code")["why_not"])
        self.assertIn("while its dispatch ran", self.dimension(completion, "security")["why_not"])

    def test_a_session_that_did_not_end_cleanly_does_not_count_in_either_tool(self):
        self.session(killed=True, outcome="failed")
        self.session("security", values=self.values("security"), tool="codex", killed=True, outcome="failed")
        completion = self.collect()
        for label in ("code", "security"):
            self.assertIn("did not end cleanly", self.dimension(completion, label)["why_not"])

    def test_a_session_stopped_at_its_time_limit_is_not_complete(self):
        self.session(outcome="timed-out")
        self.assertIn("time limit", self.dimension(self.collect(), "code")["why_not"])

    def test_collect_waits_while_a_session_runs(self):
        record = self.session()
        record.update(outcome="running", owner={"pid": os.getpid(), "host": d._host()},
                      started=d._now())
        d._write(self.root, record)
        with self.assertRaises(c.CollectError) as caught:
            self.collect()
        self.assertIn("still has a session running", str(caught.exception))

    def test_each_part_of_the_binding_is_checked_on_its_own(self):
        cases = {"names no session": {"session": None},
                 "not the prompt the dispatch sent": {"prompt": "Tier: driver\n\nanother text"},
                 "does not name the worker tier": {"tier": "worker"}}
        for why, change in cases.items():
            with self.subTest(why=why):
                record = self.session("security", values=self.values("security"))
                record.update(change)
                d._write(self.root, record)
                self.assertIn(why, self.dimension(self.collect(), "security")["why_not"])
                d._path(self.root, record).unlink()

    def test_a_transcript_with_no_prompt_or_with_text_off_the_template_does_not_count(self):
        record = self.session()
        rows = [json.loads(line) for line in self.transcript.read_text(encoding="utf-8").splitlines()]
        rows = [row for row in rows if not (row["type"] == "user" and isinstance(row["message"]["content"], str))]
        self.transcript.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        record["transcript_sha256"] = hashlib.sha256(self.transcript.read_bytes()).hexdigest()
        d._write(self.root, record)
        self.assertIn("holds no prompt", self.dimension(self.collect(), "code")["why_not"])
        text = "Tier: driver\n\nReview the change however you like."
        record = self.session("security", values=self.values("security"), prompt=text)
        record.update(prompt=text, prompt_sha256=hashlib.sha256(text.encode("utf-8")).hexdigest())
        d._write(self.root, record)
        self.assertIn("is not the template review-dimension filled",
                      self.dimension(self.collect(), "security")["why_not"])

    def test_a_session_of_another_template_is_listed_and_not_judged(self):
        self.session()
        record = self.session("red team", values=self.values("security"))
        record["template"] = "red-team"
        d._write(self.root, record)
        completion = self.collect()
        self.assertEqual(completion["skipped"], ["red team (red-team)"])
        self.assertEqual([e["label"] for e in completion["dimensions"]], ["code"])

    def test_a_codex_session_is_read_through_its_own_adapter(self):
        self.session(tool="codex")
        self.assertTrue(self.collect()["complete"])

    def test_a_pin_bump_is_judged_against_the_commits_the_pin_names(self):
        upstream = self.root / "src" / "lib"
        upstream.mkdir(parents=True)
        commits = []
        for text in ("a = 1\n", "a = 2\n"):
            (upstream / "a.py").write_text(text, encoding="utf-8")
            for args in (["init", "-q"], ["add", "a.py"], ["-c", "user.name=t", "-c", "user.email=t@example.invalid",
                                                           "commit", "-q", "-m", "a"]):
                if args == ["init", "-q"] and (upstream / ".git").exists():
                    continue
                subprocess.run(["git", "-C", str(upstream), *args], check=True, capture_output=True)
            commits.append(subprocess.run(["git", "-C", str(upstream), "rev-parse", "HEAD"], check=True,
                                                        capture_output=True, text=True).stdout.strip())
        self.git("checkout", "-q", "main")     # main pins the first commit; the branch moves the pin to the second
        for commit in commits:
            self.git("update-index", "--add", "--cacheinfo", f"160000,{commit},src/lib")
            self.git("commit", "-q", "-m", "pin")
            if commit == commits[0]:
                self.git("checkout", "-q", "-B", "work")
        self.tip = self.head()
        self.session("code lib", values=self.values(base=commits[0], tip=commits[1]), record_tip=commits[1],
                     repository="src/lib")
        completion = self.collect()
        self.assertTrue(completion["complete"], completion["dimensions"])
        self.assertEqual(completion["whole_branch_pass"], "code lib")


class OwnWordsTests(Collecting):
    """Criterion 35: a dimension counts as complete only on the reviewer's own output."""

    def test_an_architecture_report_with_one_of_its_two_lines_is_incomplete(self):
        one = NONE.replace("Findings: 0\n", "Findings: 0\nBig picture: the sum. Alternative: none\n")
        self.session("architecture", values=self.values("architecture"), reply=one)
        entry = self.dimension(self.collect(), "architecture")
        self.assertFalse(entry["complete"])
        self.assertIn("'Invariants checked:'", entry["why_not"])

    def test_an_architecture_report_with_both_lines_is_complete(self):
        both = NONE.replace("Findings: 0\n", "Findings: 0\nInvariants checked: none touched; decision records read: "
                                             "none\nBig picture: the sum. Alternative: none\n")
        self.session("architecture", values=self.values("architecture"), reply=both)
        self.assertTrue(self.dimension(self.collect(), "architecture")["complete"])

    def test_the_count_of_findings_must_equal_the_table_s_rows(self):
        self.session(reply=REPLY.replace("Findings: 1", "Findings: 2"))
        self.session("security", values=self.values("security"), reply=REPLY.replace("Findings: 1\n", ""))
        self.session("test adequacy", values=self.values("test adequacy"),
                     reply=REPLY.replace("should-fix", "important"))
        self.session("performance", values=self.values("performance"), reply=REPLY.replace("Findings: 1", "Findings: one"))
        completion = self.collect()
        self.assertIn("counts 2 findings and its table holds 1", self.dimension(completion, "code")["why_not"])
        self.assertIn("'Findings:'", self.dimension(completion, "security")["why_not"])
        self.assertIn("severity", self.dimension(completion, "test adequacy")["why_not"])
        self.assertIn("gives no count", self.dimension(completion, "performance")["why_not"])

    def test_the_record_s_copy_of_the_reply_is_not_read(self):
        record = self.session(reply="I looked and it is fine.")
        record["reply"] = NONE.replace("{dimension}", "code")
        d._write(self.root, record)
        entry = self.dimension(self.collect(), "code")
        self.assertFalse(entry["complete"])
        self.assertIn("lacks the closing line", entry["why_not"])

    def test_the_round_s_sessions_are_counted_started_retried_and_not_complete(self):
        self.session()
        self.session("security", values=self.values("security"), reply="no report", outcome="no-closed-report")
        self.session("security", values=self.values("security"), attempt=2)
        self.session("architecture", values=self.values("architecture"), reply="no report",
                     outcome="no-closed-report")
        self.session("architecture", values=self.values("architecture"), reply="still none", attempt=2,
                     outcome="no-closed-report")
        completion = self.collect()
        self.assertEqual(completion["sessions"]["started"], 5)
        self.assertEqual(completion["sessions"]["retried"], 2)
        self.assertEqual(completion["sessions"]["not_complete"], 3)
        self.assertTrue(self.dimension(completion, "security")["complete"])
        self.assertEqual(completion["not_complete"], ["architecture"])
        text = self.findings(completion)
        self.assertIn("Not complete: architecture", text)
        self.assertIn("Sessions: 5 started, 2 retried, 3 not complete; 5 of 16 on the branch.", text)
        attempts = self.dimension(completion, "security")["attempts"]
        self.assertEqual([a["complete"] for a in attempts], [False, True])
        self.assertEqual(attempts[0]["inputs"]["dimension"], "security")
        self.assertEqual(text.count("| should-fix |"), 2)

    def test_the_command_prints_the_verdicts_and_exits_1_when_not_complete(self):
        self.session(reply="no report")
        out = io.StringIO()
        old = c.collect
        c.collect = lambda root, **kw: old(root, home=self.home, **kw)
        try:
            args = argparse.Namespace(review_command="collect", base=None, tip=None, branch=None, carry=None)
            with unittest.mock.patch("sys.stdout", out):
                code = r.command(self.root, args)
        finally:
            c.collect = old
        self.assertEqual(code, 1)
        self.assertIn("code: not complete", out.getvalue())


class ClosingBlockTests(unittest.TestCase):
    """The closing lines may stand anywhere among the reply's last lines, each once. The shapes are the ones the
    first real round (m4/l3-ci at b9b59f6) judged not complete: a note between the count and the last line."""

    TABLE = REPLY.split("\n\nFindings:")[0]

    def judge(self, reply, dimension="code", template="review-dimension"):
        values = {"dimension": dimension}
        return c.judge(d.load_template(ROOT, template), values, reply.replace("{dimension}", dimension))

    def test_a_note_between_the_count_and_the_last_line_still_closes(self):
        reply = self.TABLE + "\n\nFindings: 1\n\nSeparately, a startup notice says CI on main is red.\n\n" \
                             "Dimension complete: {dimension}"
        self.assertEqual(self.judge(reply)[:2], (True, None))

    def test_seven_lines_of_notes_after_the_count_still_close(self):
        notes = "\n".join(f"- note {n}, verified" for n in range(7))
        complete, why, rows = self.judge(self.TABLE + f"\n\nFindings: 1\n\n{notes}\n\nDimension complete: docs drift",
                                         "docs drift", "advisory-dimension")
        self.assertTrue(complete, why)
        self.assertEqual(len(rows), 1)

    def test_the_closing_lines_may_come_in_any_order(self):
        reply = self.TABLE + "\n\nDimension complete: {dimension}\nFindings: 1"
        self.assertTrue(self.judge(reply)[0])

    def test_a_closing_line_above_the_last_block_does_not_count(self):
        notes = "\n".join(f"note {n}" for n in range(c.BLOCK))
        complete, why, _ = self.judge(self.TABLE + f"\n\nFindings: 1\n{notes}\nDimension complete: {{dimension}}")
        self.assertFalse(complete)
        self.assertIn("lacks the closing line 'Findings:'", why)

    def test_a_closing_line_given_twice_in_the_last_block_does_not_close(self):
        complete, why, _ = self.judge(self.TABLE + "\n\nFindings: 1\nFindings: 2\nDimension complete: {dimension}")
        self.assertFalse(complete)
        self.assertIn("'Findings:' 2 times", why)

    def test_a_count_above_the_last_block_does_not_stand_in_for_the_closing_line_s(self):
        # The closing line has no number; a count quoted earlier in the reply, above the last block, is not read.
        quoted = "Findings: 1\n" + "\n".join(f"note {n}" for n in range(c.BLOCK)) + "\n"
        complete, why, _ = self.judge(quoted + self.TABLE + "\n\nFindings: one\nDimension complete: {dimension}")
        self.assertFalse(complete)
        self.assertIn("gives no count of findings", why)

    def edge(self, notes):
        """A reply whose Findings: line is the (notes + 2)th line from the end that holds text, blank lines between."""
        between = "\n\n".join(f"note {n}" for n in range(notes))
        return self.TABLE + f"\n\nFindings: 1\n\n{between}\n\n\nDimension complete: {{dimension}}\n\n"

    def test_a_closing_line_that_is_the_12th_line_with_text_counts(self):
        self.assertEqual(self.judge(self.edge(c.BLOCK - 2))[:2], (True, None))

    def test_a_closing_line_that_is_the_13th_line_with_text_does_not(self):
        complete, why, _ = self.judge(self.edge(c.BLOCK - 1))
        self.assertFalse(complete)
        self.assertIn("lacks the closing line 'Findings:'", why)

    RECHECK = {"rows": "| 4 | code | should-fix | obvious-fix | a.py:1 | x | y | fixed |"}

    def recheck(self, reply):
        return c.judge(d.load_template(ROOT, "review-recheck"), self.RECHECK, reply)

    def test_a_re_check_with_a_note_after_its_closing_line_is_complete(self):
        complete, why, verdicts = self.recheck("row 4 | confirmed | test_x guards it, verified\nRe-check complete\n\n"
                                               "A note after the line.")
        self.assertTrue(complete, why)
        self.assertEqual(verdicts[0][:2], ("4", "confirmed"))

    def test_a_re_check_with_its_closing_line_twice_or_missing_is_not_complete(self):
        twice = self.recheck("row 4 | confirmed | verified\nRe-check complete\nRe-check complete")
        self.assertIn("'Re-check complete' 2 times", twice[1])
        missing = self.recheck("row 4 | confirmed | verified\nDone.")
        self.assertIn("lacks the closing line 'Re-check complete'", missing[1])

    def test_a_missing_line_a_wrong_count_and_half_of_architecture_are_still_refused(self):
        self.assertIn("lacks the closing line 'Dimension complete: code'", self.judge(self.TABLE + "\n\nFindings: 1")[1])
        self.assertIn("counts 2 findings", self.judge(self.TABLE + "\n\nFindings: 2\nDimension complete: {dimension}")[1])
        half = self.TABLE + "\n\nFindings: 1\nBig picture: the sum\nnote\nDimension complete: {dimension}"
        self.assertIn("'Invariants checked:'", self.judge(half, "architecture")[1])
        both = half.replace("note\n", "Invariants checked: none touched\nnote\n")
        self.assertTrue(self.judge(both, "architecture")[0])


class TableTests(Collecting):
    """The findings table and the closing lines, read as the template asks for them."""

    def judged(self, reply, dimension="code"):
        self.session(dimension, values=self.values(dimension), reply=reply)
        return self.dimension(self.collect(), dimension)

    def test_a_quoted_table_line_outside_the_findings_table_is_not_a_finding(self):
        reply = REPLY.replace("\n\nFindings: 1", "\n\nThe page's own table reads:\n| Rule | Enforced by |\n\nFindings: 1")
        entry = self.judged(reply)
        self.assertTrue(entry["complete"], entry["why_not"])
        self.assertEqual(entry["findings"], 1)

    def test_a_table_whose_header_does_not_name_severity_is_not_the_findings_table(self):
        entry = self.judged(REPLY.replace("| # | Severity |", "| # | Grade |"))
        self.assertIn("counts 1 findings and its table holds 0", entry["why_not"])

    def test_a_line_of_the_findings_table_that_is_not_a_numbered_finding_fails(self):
        entry = self.judged(REPLY.replace("| 1 | should-fix", "| see below |\n| 1 | should-fix"))
        self.assertIn("not a numbered finding", entry["why_not"])

    def test_a_kind_off_the_labels_fails(self):
        self.assertIn("kind", self.judged(REPLY.replace("obvious-fix", "quick-win"))["why_not"])

    def test_a_row_without_the_template_s_six_cells_fails(self):
        self.assertIn("not the template's 6", self.judged(REPLY.replace(" calc.py:2 |", ""))["why_not"])

    def test_two_rows_with_one_number_fail(self):
        row = "| 1 | should-fix | obvious-fix | calc.py:2 | add has no test | read calc.py, verified |"
        reply = REPLY.replace(row, row + "\n" + row).replace("Findings: 1", "Findings: 2")
        self.assertIn("two rows are numbered 1", self.judged(reply)["why_not"])

    def test_two_labels_on_one_line_or_a_label_with_nothing_after_it_do_not_close(self):
        one_line = NONE.replace("Findings: 0\n", "Findings: 0\nInvariants checked: Big picture: the sum\n")
        empty = NONE.replace("Findings: 0\n", "Findings: 0\nInvariants checked:\nBig picture: the sum\n")
        self.session("architecture", values=self.values("architecture"), reply=one_line)
        self.assertIn("'Big picture:'", self.dimension(self.collect(), "architecture")["why_not"])
        self.session("architecture", values=self.values("architecture"), reply=empty, attempt=2)
        self.assertIn("'Invariants checked:'",
                      self.dimension(self.collect(), "architecture")["attempts"][1]["why_not"])
        later = NONE.replace("Findings: 0\n", "Findings: 0\nInvariants checked: none touched\nSo, Big picture: the sum\n")
        self.session("security", values=self.values("architecture"), reply=later)
        self.assertIn("'Big picture:'", self.dimension(self.collect(), "security")["why_not"])


class RoundsTests(Collecting):
    """Criterion 36: a delta round re-checks every earlier row marked fixed, and a mark needs a whole-branch pass."""

    def setUp(self):
        super().setUp()
        self.first_round()

    def delta(self, whole=True, recheck=None):
        self.session(values=self.values(base=self.first))
        if whole:
            self.session("whole-branch", values=self.values(), whole_branch=True)
        if recheck is not None:
            rows = d._rows(self.root, f"{self.earlier.relative_to(self.root).as_posix()}#review-of-{self.first}:1",
                           "rows")
            values = {"rows": rows, "base commit": self.first, "tip commit": self.tip, "tier": "driver"}
            self.session("re-check", "review-recheck", values=values, reply=recheck)

    def test_an_earlier_row_marked_fixed_and_not_re_checked_leaves_the_review_incomplete(self):
        self.delta()
        completion = self.collect()
        self.assertFalse(completion["complete"])
        self.assertEqual(completion["not_rechecked"], [1])
        self.assertIn("Not complete: the re-check of row 1", self.findings(completion))

    def test_a_row_the_re_check_confirms_is_carried_with_the_confirmation(self):
        self.delta(recheck="row 1 | confirmed | tests.test_calc fails without the fix, verified\nRe-check complete")
        completion = self.collect()
        self.assertTrue(completion["complete"], completion["not_complete"])
        self.assertEqual(completion["earlier_findings"], self.earlier.relative_to(self.root).as_posix())
        self.assertEqual(completion["range"], f"{self.first}..{self.tip}")
        text = self.findings(completion)
        self.assertIn(f"| fixed: tests.test_calc; confirmed by the re-check at {self.tip[:12]} |", text)
        self.assertIn("| 2 | code | should-fix |", text)
        self.assertIn("| 3 | whole-branch | should-fix |", text)

    def test_a_row_the_re_check_reopens_becomes_a_new_open_row(self):
        self.delta(recheck="row 1 | reopened | no test guards it, verified\nRe-check complete")
        completion = self.collect()
        self.assertEqual(completion["rechecked"][0]["new_row"], 2)
        text = self.findings(completion)
        self.assertIn(f"reopened by the re-check at {self.tip[:12]} as row 2 |", text)
        self.assertIn("| 2 | code, reopened | should-fix | obvious-fix | calc.py:2 | add has no test | "
                      "row 1 \\| reopened \\| no test guards it, verified | open |", text)

    def test_a_re_check_that_skips_a_row_is_not_complete(self):
        self.delta(recheck="All good.\nRe-check complete")
        completion = self.collect()
        self.assertIn("row 1 one line", self.dimension(completion, "re-check")["why_not"])
        self.assertEqual(completion["not_rechecked"], [1])

    def test_a_branch_with_no_whole_branch_pass_is_not_complete(self):
        self.delta(whole=False, recheck="row 1 | confirmed | tests.test_calc verified\nRe-check complete")
        completion = self.collect()
        self.assertIsNone(completion["whole_branch_pass"])
        self.assertEqual(completion["not_complete"], ["the whole-branch pass"])
        self.delta_whole = self.session("whole-branch", values=self.values(), whole_branch=True)
        completion = self.collect()
        self.assertEqual(completion["whole_branch_pass"], "whole-branch")
        self.assertTrue(completion["complete"])

    def test_collecting_again_keeps_the_dispositions_written_at_the_tip(self):
        self.delta(recheck="row 1 | confirmed | tests.test_calc verified\nRe-check complete")
        completion = self.collect()
        path = self.root / completion["findings_record"]
        path.write_text(path.read_text(encoding="utf-8").replace("verified | open |\n| 3",
                                                                 "verified | declined: by design |\n| 3"),
                        encoding="utf-8")
        again = self.findings(self.collect())
        self.assertIn("| 2 | code | should-fix | obvious-fix | calc.py:2 | add has no test | read calc.py, verified | "
                      "declined: by design |", again)
        self.assertEqual(again.count("confirmed by the re-check"), 1)


    def test_collecting_a_complete_tip_again_as_not_complete_writes_nothing(self):
        """The defect register's row on a second collect at an earlier tip: after a template edit, the stored prompts
        no longer match, and the complete review's records were rewritten as not complete, its reopened rows lost."""
        self.delta(recheck="row 1 | reopened | no test guards it, verified\nRe-check complete")
        completion = self.collect()
        self.assertTrue(completion["complete"], completion["not_complete"])
        records = [self.root / completion["findings_record"], c.completion_path(self.root, "work", self.tip)]
        before = [path.read_bytes() for path in records]
        for name in ("review-recheck", "review-dimension"):      # the re-check's template, and a dimension's
            with self.subTest(template=name):
                template = self.root / f"wslib/templates/{name}.txt"
                text = template.read_text(encoding="utf-8")
                self.addCleanup(template.write_text, text, encoding="utf-8")
                template.write_text(text.replace("Edit nothing.", "Edit nothing at all."), encoding="utf-8")
                self.assertNotEqual(template.read_text(encoding="utf-8"), text)
                with self.assertRaises(c.CollectError) as raised:
                    self.collect()
                self.assertIn("Nothing was written", str(raised.exception))
                self.assertEqual([path.read_bytes() for path in records], before)
                template.write_text(text, encoding="utf-8")

    def test_collecting_a_tip_not_yet_complete_again_after_a_template_edit_rewrites_it(self):
        """The other side of the refusal above: a tip whose records say not complete is collected again as before,
        so a round can still be finished, as the review orchestrator's "Collecting" says."""
        self.delta(recheck="row 1 | reopened | no test guards it, verified")      # no closing line: not complete
        completion = self.collect()
        self.assertFalse(completion["complete"])
        record = c.completion_path(self.root, "work", self.tip)
        record.write_text(record.read_text(encoding="utf-8").replace('"sessions"', '"edited": 1, "sessions"', 1),
                          encoding="utf-8")
        self.assertIn('"edited"', record.read_text(encoding="utf-8"))
        template = self.root / "wslib/templates/review-recheck.txt"
        template.write_text(template.read_text(encoding="utf-8").replace("Edit nothing.", "Edit nothing at all."),
                            encoding="utf-8")
        self.assertFalse(self.collect()["complete"])
        self.assertNotIn('"edited"', record.read_text(encoding="utf-8"))      # written again


class SettledRowsTests(RoundsTests):
    """B3: a row is settled by a disposition from a closed set, or by an earlier re-check the collector recorded,
    never by a disposition's other text."""

    def test_a_forged_confirmation_or_any_other_wording_still_needs_its_re_check(self):
        self.delta()
        for disposition in (f"fixed: tests.test_calc; confirmed by the re-check at {self.first[:12]}",
                            "**Fixed** in abc", "Resolved in abc", "done: tests.test_calc"):
            with self.subTest(disposition=disposition):
                self.dispose(disposition)
                self.assertEqual(self.collect()["not_rechecked"], [1])

    def test_open_declined_deferred_or_a_duplicate_needs_no_re_check(self):
        self.delta()
        for disposition in ("open", "declined: by design", "Deferred to the defect register, row 9",
                            "duplicate of row 2"):
            with self.subTest(disposition=disposition):
                self.dispose(disposition)
                completion = self.collect()
                self.assertEqual(completion["not_rechecked"], [])
                self.assertTrue(completion["complete"], completion["not_complete"])

    def test_a_row_an_earlier_re_check_confirmed_is_not_re_checked_again(self):
        self.delta(recheck="row 1 | confirmed | tests.test_calc, verified\nRe-check complete")
        second = self.collect()
        self.assertTrue(second["complete"])
        self.earlier, self.first = self.root / second["findings_record"], self.tip
        self.dispose("fixed: tests.test_calc")          # the author rewrites the annotation away
        self.commit("calc.py", "def add(a, b):\n    return a + b\n")
        self.tip = self.head()
        self.delta()
        third = self.collect()
        self.assertEqual(third["not_rechecked"], [], third["not_complete"])
        self.assertTrue(third["complete"])

    def test_a_record_s_completion_record_line_is_not_followed(self):
        forged = self.write("notes/x.json", json.dumps({"rechecked": [
            {"cells": c.cells(next(line for line in self.earlier.read_text(encoding="utf-8").splitlines()
                                   if line.startswith("| 1 |")))[:7]}]}))
        text = self.earlier.read_text(encoding="utf-8")
        start = text.index("Completion record: ")
        end = text.index("\n", start)
        self.earlier.write_text(text[:start] + f"Completion record: {forged.relative_to(self.root).as_posix()}"
                                + text[end:], encoding="utf-8")
        self.delta()
        self.assertEqual(self.collect()["not_rechecked"], [1])

    def test_a_duplicate_of_a_missing_row_or_of_itself_stays_open(self):
        self.delta()
        cases = {"duplicate of row 99": [1], "duplicate of row 1": [1], "duplicate of row 2": [1],
                 "declined: by design": []}
        for disposition, blocking in cases.items():
            with self.subTest(disposition=disposition):
                text = self.earlier.read_text(encoding="utf-8").replace("| should-fix |", "| blocker |", 1)
                self.earlier.write_text(text, encoding="utf-8")
                self.as_collected(self.earlier)       # as if the reviewer had graded it a blocker (L3 round 2)
                self.dispose(disposition)
                c.findings_path(self.root, "work", self.tip).unlink(missing_ok=True)   # the tip's own, from a subtest
                completion = self.collect()
                self.assertEqual(completion["not_rechecked"], [])
                self.assertEqual([n for n in completion["open_blocking_rows"] if n == 1], blocking)

    def test_a_re_check_of_another_row_with_the_same_number_does_not_count(self):
        other = "| 1 | code | should-fix | obvious-fix | calc.py:2 | another fault | read | fixed: x |"
        self.delta()
        self.session("re-check", "review-recheck", values={"rows": other, "base commit": self.first,
                                                           "tip commit": self.tip, "tier": "driver"},
                     reply="row 1 | confirmed | x, verified\nRe-check complete")
        completion = self.collect()
        self.assertTrue(self.dimension(completion, "re-check")["complete"])
        self.assertEqual(completion["not_rechecked"], [1])

    def test_a_re_check_with_two_lines_for_a_row_is_not_complete(self):
        self.delta(recheck="row 1 | confirmed | tests.test_calc verified\nrow 1 | reopened | no test, verified\nRe-check complete")
        self.assertIn("row 1 one line", self.dimension(self.collect(), "re-check")["why_not"])

    def test_a_re_check_line_with_both_verdicts_is_not_complete(self):
        self.delta(recheck="row 1 | confirmed, or reopened | verified\nRe-check complete")
        self.assertIn("row 1 one line", self.dimension(self.collect(), "re-check")["why_not"])

    ROW = {"rows": "| 23 | code | nit | obvious-fix | a.py | a fault | read | fixed: x |"}

    def judged(self, *lines, why=None):
        """The verdict a re-check of row 23 gives in these lines, or None when its reply is not complete; why: words
        the refusal must hold."""
        complete, reason, rows = c.judge(d.load_template(ROOT, "review-recheck"), self.ROW,
                                         "\n".join(lines + ("Re-check complete",)))
        self.assertEqual(complete, reason is None)
        if why is not None and not complete:
            self.assertIn(why, reason)
        return rows[0][1] if complete else None

    def test_a_re_check_s_verdict_is_its_own_field_and_the_evidence_is_never_read_for_one(self):
        """Q147 and the review of c035272, row 69: the same reading failed twice, once on each side."""
        cases = {"row 23 | confirmed | test_x. Verified, read: the reopened row 3 is added": "confirmed",
                 'row 23 | confirmed | test_x, which strips ", reopened" from a label, verified': "confirmed",
                 "row 23 | reopened | the fix confirmed at abc1234 is gone, verified": "reopened",
                 "row 23 | reopened | fixed for wslib/collect.py, not for wslib/mark.py, verified": "reopened",
                 "row 23 | confirmed | test_x, but reopened for the page": "confirmed",      # against the template
                 "row 23 | confirmed for wslib/collect.py but reopened for wslib/mark.py | test_x": None,
                 "row 23 | confirmed for the code; reopened for the page | test_x": None,
                 "row 23 | confirmed, reopened | test_x": None,
                 "row 23 | confirmed/reopened | test_x": None,
                 "row 23 | confirmed in part | test_x": None,
                 "row 23 | not confirmed | test_x": None,
                 "row 23 | fixed | test_x": None,
                 "row 23 | | confirmed": None,
                 "row 23 | test_x | confirmed": None,
                 "row 23 | confirmed": None,
                 "row 23 | confirmed |": None,
                 "row 23, confirmed, test_x, verified": None,
                 "row 23 confirmed | test_x, verified": None,
                 "row 2 | confirmed | test_x, verified": None,
                 "row 230 | confirmed | test_x, verified": None,
                 "rows 23 and 24 | confirmed | test_x, verified": None}
        for line, verdict in cases.items():
            with self.subTest(line):
                self.assertEqual(self.judged(line), verdict)

    def test_markdown_around_a_re_check_s_fields_is_harmless(self):
        for line in ("| 23 | confirmed | test_x, verified |", "| Row 23 | **Confirmed** | test_x, verified |",
                     "- row 23 | `confirmed` | test_x, verified", "* **row 23** | confirmed | `a | b`, verified",
                     "**Row 23 | confirmed | test_x, verified**", "`row 23 | confirmed | test_x, verified`",
                     "  > row 23|confirmed|test_x, verified", "23 | CONFIRMED | test_x, verified"):
            with self.subTest(line):
                self.assertEqual(self.judged(line), "confirmed")
        self.assertEqual(self.judged("| Row | Verdict | Evidence |", "|---|---|---|", "| 23 | reopened | no test |"),
                         "reopened")

    def test_a_second_line_for_a_row_is_refused_whatever_its_verdict_field_holds(self):
        own = "row 23 | confirmed | test_x, verified"
        for second in (own, "row 23 | reopened | on a second look", "row 23 | partly | the page is not fixed",
                       "- **Row 23** | | see above"):
            with self.subTest(second):
                self.assertIsNone(self.judged(own, second))
                self.assertIsNone(self.judged(second, own))

    def test_any_other_line_with_a_bar_refuses_the_reply(self):
        """The review of c7ee452, row 123: a line that names the row some other way was skipped, so a reopen beside a
        confirmation went unread, even for a blocker."""
        own = "row 23 | confirmed | test_x, verified"
        for other in ("row 23 (the page) | reopened | still stale", "rows 23 and 24 | reopened | still stale",
                      "row #23 | reopened | still stale", "Row 23, the page | reopened | still stale",
                      "1) 23 | reopened | still stale", "row 2 | partly | the page", "a note: `git diff | wc -l`",
                      "| Row | State | Evidence |"):
            with self.subTest(other):
                self.assertIsNone(self.judged(own, other, why="a line with a bar that is no row's line"))
                self.assertIsNone(self.judged(other, own, why="a line with a bar that is no row's line"))
        for harmless in ("row 2 | reopened | another row's line, in the form", "| Row | Verdict | Evidence |",
                         "|---|---|---|", "a pipe written as \\| in a note"):
            with self.subTest(harmless):
                self.assertEqual(self.judged(own, harmless), "confirmed")

    def test_a_sent_row_written_with_a_leading_zero_is_that_row(self):
        """The follow-up's review, round 2, row 45: `row 023` passed as a line about another row."""
        self.assertIsNone(self.judged("row 23 | confirmed | test_x, verified", "row 023 | reopened | still stale"))
        self.assertEqual(self.judged("row 023 | confirmed | test_x, verified"), "confirmed")

    def test_an_ordered_list_s_number_before_the_word_row_is_markdown(self):
        for line in ("1. row 23 | confirmed | test_x, verified", "12) Row 23 | confirmed | test_x, verified"):
            with self.subTest(line):
                self.assertEqual(self.judged(line), "confirmed")

    TWO = {"rows": "| 23 | code | nit | obvious-fix | a.py | a fault | read | fixed: x |\n"
                   "| 24 | code | nit | obvious-fix | b.py | b fault | read | fixed: y |"}

    def test_a_re_check_of_two_rows_judges_each(self):
        """The review of c7ee452, row 125: a reader that stopped after the first row passed every test."""
        template = d.load_template(ROOT, "review-recheck")

        def judge(*lines):
            complete, why, rows = c.judge(template, self.TWO, "\n".join(lines + ("Re-check complete",)))
            return {number: verdict for number, verdict, _ in rows} if complete else why

        both = judge("row 24 | reopened | b.py still fails, verified", "row 23 | confirmed | test_x, verified")
        self.assertEqual(both, {"23": "confirmed", "24": "reopened"})
        self.assertIn("row 24 one line", judge("row 23 | confirmed | test_x, verified"))
        self.assertIn("row 24 one line", judge("row 23 | confirmed | test_x, verified", "row 24 | partly | b.py"))
        self.assertIn("row 23 one line", judge("row 23 | fixed | test_x", "row 24 | confirmed | test_y, verified"))

    def test_a_line_that_counts_rows_is_no_row_s_line(self):
        own = "row 23 | confirmed | test_x, verified"
        for count in ("23 confirmed, 2 reopened", "23 confirmed and 2 reopened.", "23 rows were reopened",
                      "23 of 25 confirmed", "Row 23: the README is fixed, but its docstring is not."):
            with self.subTest(count):
                self.assertEqual(self.judged(count, own), "confirmed")
                self.assertIsNone(self.judged(count))

    def test_the_re_check_s_prompt_gives_the_form_its_line_is_judged_by(self):
        sent = d.load_template(ROOT, "review-recheck").fill(
            {"rows": "| 1 | x |", "base commit": self.first, "tip commit": self.tip, "tier": "driver"})
        form = [line for line in sent.splitlines() if line.startswith("row NUMBER |")]
        self.assertEqual(len(form), 1, sent)
        for verdict in ("confirmed", "reopened"):
            self.assertEqual(self.judged(form[0].replace("NUMBER", "23").replace("VERDICT", verdict)), verdict)
        self.assertIsNone(self.judged(form[0].replace("NUMBER", "23")))
        self.assertIn("VERDICT is one word, confirmed or reopened", sent)
        self.assertIn("A fault fixed only in part is reopened", sent)


class DuplicateChainTests(unittest.TestCase):
    """D1: a duplicate is followed to the row it names."""

    @staticmethod
    def rows(*dispositions):
        return {str(n): [str(n), "code", "blocker", "obvious-fix", "a.py", f"fault {n}", "read", disposition]
                for n, disposition in enumerate(dispositions, 1)}

    def test_a_duplicate_takes_the_state_of_the_row_it_ends_at(self):
        cases = [(("duplicate of row 2", "duplicate of row 1"), "open"),       # a loop
                 (("duplicate of row 2", "duplicate of row 3", "duplicate of row 2"), "open"),
                 (("duplicate of row 2", "declined: by design"), "open"),
                 (("duplicate of row 2", "open"), "open"),
                 (("duplicate of row 9",), "open"),
                 (("duplicate of row 2", "duplicate of row 3", "fixed: tests.x"), "settled"),
                 (("duplicate of row 2", "deferred to the defect register, row 4"), "settled")]
        for dispositions, expected in cases:
            with self.subTest(dispositions=dispositions):
                rows = self.rows(*dispositions)
                self.assertEqual(c.state(rows["1"], rows), expected)

    def test_a_row_that_is_not_a_duplicate_keeps_its_own_state(self):
        rows = self.rows("open", "declined: x", "fixed: tests.x")
        self.assertEqual([c.state(rows[n], rows) for n in "123"], ["open", "settled", "re-check"])
        self.assertEqual(c.state(rows["3"], rows, {tuple(rows["3"][:7])}), "settled")


class EarlierRecordsTests(Collecting):
    """B1 and B2: no earlier row is lost to a rebase or a new branch name, and the caller does not name the base."""

    def test_a_rebase_that_keeps_the_patch_carries_the_earlier_rows(self):
        self.session()
        first = self.collect()
        self.earlier = self.root / first["findings_record"]
        self.dispose("fixed: tests.test_calc")
        self.git("add", "--", "docs")
        self.git("commit", "-q", "-m", "records")
        self.git("checkout", "-q", "main")
        self.commit("other.py", "x = 1\n")
        self.git("checkout", "-q", "work")
        self.git("rebase", "-q", "main")
        self.base, self.tip = self.git("merge-base", "main", "HEAD").strip(), self.head()
        self.session(values=self.values())
        completion = self.collect()
        self.assertEqual(completion["earlier_findings"], self.earlier.relative_to(self.root).as_posix())
        self.assertEqual(completion["not_rechecked"], [1])

    def test_a_rebase_that_changes_the_patch_fails_closed_until_a_record_is_carried(self):
        self.session()
        self.earlier = self.root / self.collect()["findings_record"]
        self.write("calc.py", "def add(a, b):\n    return a + b  # amended\n")
        self.git("add", "--", "calc.py")
        self.git("commit", "-q", "--amend", "--no-edit")
        self.tip = self.head()
        self.session(values=self.values())
        with self.assertRaises(c.CollectError) as caught:
            self.collect()
        self.assertIn("--carry", str(caught.exception))
        self.assertIn(self.earlier.name, str(caught.exception))
        completion = self.collect(carry=self.earlier.relative_to(self.root).as_posix())
        self.assertEqual(completion["earlier_findings"], self.earlier.relative_to(self.root).as_posix())
        self.assertIn("Carries: " + completion["earlier_findings"], self.findings(completion))

    def test_a_new_branch_name_carries_the_earlier_rows(self):
        self.first_round()
        self.git("checkout", "-q", "-b", "work2")
        self.session(values=self.values(), branch="work2")
        completion = self.collect(branch="work2")
        self.assertEqual(completion["earlier_findings"], self.earlier.relative_to(self.root).as_posix())
        self.assertEqual(completion["not_rechecked"], [1])

    def test_a_record_at_or_before_the_merge_base_is_not_carried(self):
        old = c.findings_path(self.root, "work", self.base)
        old.parent.mkdir(parents=True, exist_ok=True)
        old.write_text(f"### Review of {self.base}\n\n| 1 | code | blocker | decision | a | b | c | open |\n",
                       encoding="utf-8")
        self.paired(old)
        self.session()
        self.assertIsNone(self.collect()["earlier_findings"])

    def test_two_earlier_records_none_after_the_other_are_refused(self):
        self.first_round()
        twin = c.findings_path(self.root, "other", self.first)
        twin.parent.mkdir(parents=True, exist_ok=True)
        twin.write_text(self.earlier.read_text(encoding="utf-8"), encoding="utf-8")
        self.paired(twin)
        self.session(values=self.values())
        with self.assertRaises(c.CollectError) as caught:
            self.collect()
        # The twin's advice (M4 slice L3): both review one commit, so neither is "after" the other; it names the
        # commit and says what --carry keeps and what it sets aside.
        self.assertIn(f"review the same commit {self.first[:12]}", str(caught.exception))
        self.assertIn("Give --carry with the one whose rows and dispositions to keep", str(caught.exception))
        self.assertNotIn("none after the others", str(caught.exception))

    def test_a_new_branch_name_and_an_amend_carry_an_open_blocker(self):
        self.session(reply=REPLY.replace("should-fix", "blocker"))
        self.earlier = self.root / self.collect()["findings_record"]
        self.git("checkout", "-q", "-b", "work2")
        self.git("commit", "-q", "--amend", "-m", "calc, reworded")     # the same patch, a new commit
        self.tip = self.head()
        self.session(values=self.values(), reply=NONE, branch="work2")
        completion = self.collect(branch="work2")
        self.assertEqual(completion["earlier_findings"], self.earlier.relative_to(self.root).as_posix())
        self.assertEqual(completion["open_blocking_rows"], [1])
        self.assertIn("| 1 | code | blocker |", self.findings(completion))

    def test_an_unplaced_record_in_another_branch_s_folder_is_not_carried(self):
        self.session()
        self.earlier = self.root / self.collect()["findings_record"]
        stray = c.findings_path(self.root, "elsewhere", "f" * 40)
        stray.parent.mkdir(parents=True, exist_ok=True)
        stray.write_text(self.earlier.read_text(encoding="utf-8").replace(self.tip, "f" * 40)
                         .replace("Patch id: ", "Patch id: 0"), encoding="utf-8")
        self.paired(stray)
        self.commit("calc.py", "def add(a, b):\n    return b + a\n")
        self.tip = self.head()
        self.session(values=self.values())
        self.assertEqual(self.collect()["earlier_findings"], self.earlier.relative_to(self.root).as_posix())

    def test_two_records_at_one_commit_are_carried_once_carry_names_one(self):
        self.first_round()
        twin = c.findings_path(self.root, "pr-9", self.first)
        twin.parent.mkdir(parents=True, exist_ok=True)
        twin.write_text(self.earlier.read_text(encoding="utf-8"), encoding="utf-8")
        self.paired(twin)
        completion = c.completion_path(self.root, "pr-9", self.first)      # a collect under a second name writes both
        completion.parent.mkdir(parents=True, exist_ok=True)
        completion.write_text(c.completion_path(self.root, "work", self.first).read_text(encoding="utf-8"),
                              encoding="utf-8")
        self.session(values=self.values())
        with self.assertRaises(c.CollectError):
            self.collect()
        for chosen in (self.earlier, twin):
            with self.subTest(carry=chosen.parent.name):
                completion = self.collect(carry=chosen.relative_to(self.root).as_posix())
                self.assertEqual(completion["earlier_findings"], chosen.relative_to(self.root).as_posix())
                self.assertEqual(completion["not_rechecked"], [1])
                other = twin if chosen == self.earlier else self.earlier
                self.assertEqual(completion["set_aside"], [other.relative_to(self.root).as_posix()])
                self.assertIn(f"Set aside: {other.relative_to(self.root).as_posix()}", self.findings(completion))

    def test_a_record_set_aside_once_is_not_asked_about_again(self):
        self.first_round("open")
        twin = c.findings_path(self.root, "pr-9", self.first)
        twin.parent.mkdir(parents=True, exist_ok=True)
        twin.write_text(self.earlier.read_text(encoding="utf-8"), encoding="utf-8")
        self.paired(twin)
        self.session(values=self.values())
        second = self.collect(carry=self.earlier.relative_to(self.root).as_posix())
        middle = self.tip
        self.commit("calc.py", "def add(a, b):\n    return a + b\n")
        self.tip = self.head()
        self.session(values=self.values(base=middle))
        self.session("whole-branch", values=self.values(), whole_branch=True)
        third = self.collect()
        self.assertEqual(third["earlier_findings"], second["findings_record"])
        self.assertEqual(third["set_aside"], [])

    def test_a_twin_of_an_older_record_is_refused_without_carry(self):
        self.first_round("open")
        self.session(values=self.values(base=self.first))
        self.session("whole-branch", values=self.values(), whole_branch=True)
        second = self.collect()
        twin = c.findings_path(self.root, "pr-9", self.first)
        twin.parent.mkdir(parents=True, exist_ok=True)
        twin.write_text(self.earlier.read_text(encoding="utf-8"), encoding="utf-8")
        self.paired(twin)
        middle = self.tip
        self.commit("calc.py", "def add(a, b):\n    return a + b\n")
        self.tip = self.head()
        self.session(values=self.values(base=middle))
        with self.assertRaises(c.CollectError) as caught:
            self.collect()
        self.assertIn(twin.relative_to(self.root).as_posix(), str(caught.exception))
        self.assertEqual(self.collect(carry=second["findings_record"])["set_aside"],
                         [twin.relative_to(self.root).as_posix()])

    def test_a_base_other_than_the_merge_base_is_refused(self):
        self.session()
        with self.assertRaises(c.CollectError) as caught:
            self.collect(base=self.tip)
        self.assertIn("not the tip's merge base", str(caught.exception))


class EndToEndTests(Collecting):
    """`ws.py dispatch` writes the fields collect binds a transcript by: its prompt's hash, the session, the worktree,
    the session's end and the transcript's hash then."""

    AGENT = r'''
import datetime, json, os, pathlib, sys
spec = json.loads(sys.argv[1])
prompt = sys.stdin.read()
rows = json.loads(pathlib.Path(spec["rows"]).read_text(encoding="utf-8"))
now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
for row in rows:
    if "sessionId" in row:
        row["sessionId"] = spec["session"]
first = next(row for row in rows if row["type"] == "user" and isinstance(row["message"]["content"], str))
first.update(cwd=os.getcwd(), timestamp=now)
first["message"]["content"] = prompt
[row for row in rows if row["type"] == "assistant"][-1]["message"]["content"] = [{"type": "text", "text": spec["reply"]}]
place = pathlib.Path(spec["home"]) / ".claude" / "projects" / "-dispatch"
place.mkdir(parents=True, exist_ok=True)
(place / (spec["session"] + ".jsonl")).write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
print(json.dumps({"type": "system", "subtype": "init", "session_id": spec["session"], "model": "stand-in"}), flush=True)
print(json.dumps({"type": "result", "is_error": False, "result": spec["reply"], "session_id": spec["session"]}),
      flush=True)
'''

    class Tool(d.ClaudeCode):
        name = "stand-in"

        def __init__(self, folder, home, reply):
            self.script, self.home = pathlib.Path(folder) / "agent.py", home
            self.script.write_text(EndToEndTests.AGENT, encoding="utf-8")
            rows = pathlib.Path(folder) / "rows.json"
            rows.write_text(json.dumps(TRANSCRIPTS["claude-code"]["clean"]), encoding="utf-8")
            self.spec = {"rows": str(rows), "home": str(home), "reply": reply,
                         "session": "12345678-aaaa-4bbb-8ccc-1234567890ab"}

        def command(self, model, effort, writes, settings_file):
            return [sys.executable, str(self.script), json.dumps(self.spec)]

        def transcript(self, session, home=None):
            return super().transcript(session, home or self.home)

    def test_a_session_dispatch_started_is_collected(self):
        tool = self.Tool(tempfile.mkdtemp(dir=self.scratch), self.home, REPLY.replace("{dimension}", "code"))
        raw = self.inputs()
        record = d.dispatch(self.root, "review-dimension", "driver", raw, adapter=tool, whole_branch=True)
        self.assertEqual(record["outcome"], "closed")
        self.assertTrue(record["worktree"].startswith(f"dispatch-{self.tip[:12]}-whole-branch-"))
        self.assertEqual(record["repository"], ".")
        self.assertTrue(record["transcript_sha256"])
        completion = c.collect(self.root, home=self.home, adapters={"stand-in": tool})
        self.assertTrue(completion["complete"], completion["dimensions"])

    def test_a_reply_collect_would_not_count_gets_its_retry_from_the_dispatch(self):
        bad = REPLY.replace("{dimension}", "code").replace("should-fix", "major")
        tool = self.Tool(tempfile.mkdtemp(dir=self.scratch), self.home, bad)
        record = d.dispatch(self.root, "review-dimension", "driver", self.inputs(), adapter=tool, whole_branch=True)
        self.assertEqual(record["outcome"], "no-closed-report")
        tool.spec.update(session="22345678-aaaa-4bbb-8ccc-1234567890ab", reply=REPLY.replace("{dimension}", "code"))
        retry = d.dispatch(self.root, "review-dimension", "driver", self.inputs(), adapter=tool, whole_branch=True)
        self.assertEqual((retry["attempt"], retry["outcome"]), (2, "closed"))
        self.assertTrue(c.collect(self.root, home=self.home, adapters={"stand-in": tool})["complete"])


if __name__ == "__main__":
    unittest.main()
