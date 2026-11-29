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
                prompt=None, whole_branch=False, killed=False):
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
        record = {"version": 1, "template": template, "label": label, "branch": "work", "tip": tip, "base": None,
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
        for commit in commits:
            self.git("update-index", "--add", "--cacheinfo", f"160000,{commit},src/lib")
            self.git("commit", "-q", "-m", "pin")
        pinned_from, self.tip = self.git("rev-parse", "HEAD~1").strip(), self.head()
        self.session("code lib", values=self.values(base=commits[0], tip=commits[1]), record_tip=commits[1],
                     repository="src/lib")
        completion = self.collect(base=pinned_from)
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
        self.assertIn("gives no count", self.dimension(completion, "security")["why_not"])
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
        self.assertEqual(completion["sessions"]["not_complete"], 1)
        self.assertTrue(self.dimension(completion, "security")["complete"])
        self.assertEqual(completion["not_complete"], ["architecture"])
        text = self.findings(completion)
        self.assertIn("Not complete: architecture", text)
        self.assertIn("Sessions: 5 started, 2 retried, 1 not complete; 5 of 16 on the branch.", text)
        self.assertEqual(text.count("| should-fix |"), 2)

    def test_the_command_prints_the_verdicts_and_exits_1_when_not_complete(self):
        self.session(reply="no report")
        out = io.StringIO()
        old = c.collect
        c.collect = lambda root, **kw: old(root, home=self.home, **kw)
        try:
            args = argparse.Namespace(review_command="collect", base=None, tip=None, branch=None)
            with unittest.mock.patch("sys.stdout", out):
                code = r.command(self.root, args)
        finally:
            c.collect = old
        self.assertEqual(code, 1)
        self.assertIn("code: not complete", out.getvalue())


class RoundsTests(Collecting):
    """Criterion 36: a delta round re-checks every earlier row marked fixed, and a mark needs a whole-branch pass."""

    def setUp(self):
        super().setUp()
        self.session()
        first = self.collect()
        self.earlier = self.root / first["findings_record"]
        text = self.earlier.read_text(encoding="utf-8")
        self.earlier.write_text(text.replace("verified | open |", "verified | fixed: tests.test_calc |"),
                                encoding="utf-8")
        self.first = self.tip
        self.commit("calc.py", "def add(a, b):\n    return b + a\n")
        self.tip = self.head()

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
        self.delta(recheck="1, confirmed, tests.test_calc fails without the fix, verified\nRe-check complete")
        completion = self.collect()
        self.assertTrue(completion["complete"], completion["not_complete"])
        self.assertEqual(completion["earlier_findings"], self.earlier.relative_to(self.root).as_posix())
        self.assertEqual(completion["range"], f"{self.first}..{self.tip}")
        text = self.findings(completion)
        self.assertIn(f"| fixed: tests.test_calc; confirmed by the re-check at {self.tip[:12]} |", text)
        self.assertIn("| 2 | code | should-fix |", text)
        self.assertIn("| 3 | whole-branch | should-fix |", text)

    def test_a_row_the_re_check_reopens_becomes_a_new_open_row(self):
        self.delta(recheck="1, reopened, no test guards it, verified\nRe-check complete")
        completion = self.collect()
        self.assertEqual(completion["rechecked"][0]["new_row"], 2)
        text = self.findings(completion)
        self.assertIn(f"reopened by the re-check at {self.tip[:12]} as row 2 |", text)
        self.assertIn("| 2 | code, reopened | should-fix | obvious-fix | calc.py:2 | add has no test | "
                      "1, reopened, no test guards it, verified | open |", text)

    def test_a_re_check_that_skips_a_row_is_not_complete(self):
        self.delta(recheck="All good.\nRe-check complete")
        completion = self.collect()
        self.assertIn("row 1 one line", self.dimension(completion, "re-check")["why_not"])
        self.assertEqual(completion["not_rechecked"], [1])

    def test_a_branch_with_no_whole_branch_pass_is_not_complete(self):
        self.delta(whole=False, recheck="1 confirmed tests.test_calc verified\nRe-check complete")
        completion = self.collect()
        self.assertIsNone(completion["whole_branch_pass"])
        self.assertEqual(completion["not_complete"], ["the whole-branch pass"])
        self.delta_whole = self.session("whole-branch", values=self.values(), whole_branch=True)
        completion = self.collect()
        self.assertEqual(completion["whole_branch_pass"], "whole-branch")
        self.assertTrue(completion["complete"])

    def test_collecting_again_keeps_the_dispositions_written_at_the_tip(self):
        self.delta(recheck="1 confirmed tests.test_calc verified\nRe-check complete")
        completion = self.collect()
        path = self.root / completion["findings_record"]
        path.write_text(path.read_text(encoding="utf-8").replace("verified | open |\n| 3",
                                                                 "verified | declined: by design |\n| 3"),
                        encoding="utf-8")
        again = self.findings(self.collect())
        self.assertIn("| 2 | code | should-fix | obvious-fix | calc.py:2 | add has no test | read calc.py, verified | "
                      "declined: by design |", again)
        self.assertEqual(again.count("confirmed by the re-check"), 1)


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


if __name__ == "__main__":
    unittest.main()
