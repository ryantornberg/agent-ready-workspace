"""M4 slice L1: dispatch. Criteria 32 to 34 and 57 to 59. See wslib/dispatch.py, wslib/review.py and
parts/dispatch_templates.py.

No agent runs here. The adapters read output recorded from one real headless session of each agent tool
(tests/records/dispatch-outputs.json). A dispatch runs end to end in a throwaway repository with a stand-in agent
tool: a Python script that reads its prompt on standard input, may write files, start a child or sleep, and prints
events in Claude Code's stream-json shape.

Run: python3 -m unittest tests.test_dispatch -b
"""
import contextlib
import io
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import unittest.mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import ws  # noqa: E402
import wslib  # noqa: E402
from wslib import dispatch as d  # noqa: E402
from wslib import review as r  # noqa: E402
from tests.test_session_notices import Repository as SessionRepository  # noqa: E402

RECORDED = json.loads((ROOT / "tests/records/dispatch-outputs.json").read_text(encoding="utf-8"))
TIERS = {"driver": {"model": "opus", "effort": "high"}, "worker": {"model": "opus", "effort": "medium"},
         "mechanical": {"model": "haiku", "effort": "low"}}

AGENT = r'''
import json, os, pathlib, subprocess, sys, time
spec = json.loads(sys.argv[1])
prompt = sys.stdin.read()
pathlib.Path(spec["save"]).write_text(json.dumps({"prompt": prompt, "cwd": os.getcwd(),
    "dispatch": os.environ.get("WS_DISPATCH"), "argv": sys.argv[2:]}), encoding="utf-8")
for name, text in spec.get("write", {}).items():
    path = pathlib.Path(name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
if spec.get("child"):
    child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    pathlib.Path(spec["child"]).write_text(str(child.pid), encoding="utf-8")
print(json.dumps({"type": "system", "subtype": "init", "session_id": "s-1", "model": "stand-in"}), flush=True)
time.sleep(spec.get("sleep", 0))
if spec.get("reply") is not None:
    print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": spec["reply"],
                      "session_id": "s-1", "usage": {"input_tokens": 3, "output_tokens": 5}, "total_cost_usd": 0.01}),
          flush=True)
'''


RACE_CHILD = r'''
import json, sys, time
sys.path.insert(0, sys.argv[1])
from tests.test_dispatch import StandIn
from wslib import dispatch as d
root, raw, folder, start, branch = sys.argv[2], json.loads(sys.argv[3]), sys.argv[4], float(sys.argv[5]), sys.argv[6]
reading, asking, session = (float(value) for value in sys.argv[7:10])   # seconds of each pause, and the session's
read, alive = d.all_records, d.alive
def slow(*args, **kw):
    found = read(*args, **kw)
    time.sleep(reading)
    return found
def late(owner):
    time.sleep(asking)
    return alive(owner)
d.all_records, d.alive = slow, late
while time.time() < start:
    pass
try:
    record = d.dispatch(root, "review-dimension", "driver", raw, branch=branch or None,
                        adapter=StandIn(folder, reply="Findings: 0\nDimension complete: code", sleep=session))
    print("started:", record["outcome"], "attempt", record["attempt"])
except d.DispatchError as error:
    print("refused:", error)
'''


class StandIn(d.ClaudeCode):
    """Claude Code's reader, with a script in place of the program."""
    name = "stand-in"

    def __init__(self, folder, **spec):
        self.folder = pathlib.Path(folder)
        self.script = self.folder / "agent.py"
        self.script.write_text(AGENT, encoding="utf-8")
        self.spec = dict(spec, save=str(self.folder / "seen.json"))

    def command(self, model, effort, writes, settings_file):
        self.built = super().command(model, effort, writes, settings_file)
        return [sys.executable, str(self.script), json.dumps(self.spec), *self.built[1:]]

    def seen(self):
        return json.loads((self.folder / "seen.json").read_text(encoding="utf-8"))

    def transcript(self, session, home=None):
        return None


class Workspace(unittest.TestCase):
    """A throwaway workspace with the real templates, a manifest with a tier binding, and a branch."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.scratch = pathlib.Path(folder.name).resolve()
        self.root = self.scratch / "ws"
        self.root.mkdir()
        shutil.copytree(ROOT / d.TEMPLATES, self.root / d.TEMPLATES)
        self.write("workspace.json", json.dumps({"version": wslib.VERSION, "tiers": TIERS,
                                                    "parts": [{"use": "direct_push", "why": "a test needs the machinery list",
                                                               "machinery": ["ws.py", "wslib/", "parts/", "tests/"]}]}))
        self.write("docs/playbooks/a.md", "# A\n")
        self.write("request.txt", "Fix the sum.\n")
        self.git("init", "-q", "-b", "main")
        self.git("add", "--all")
        self.git("commit", "-q", "-m", "start")
        self.base = self.head()
        self.git("checkout", "-q", "-b", "work")
        self.commit("calc.py", "def add(a, b):\n    return a + b\n")
        self.tip = self.head()

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                               "-c", "commit.gpgsign=false", *args], check=True, capture_output=True, text=True).stdout

    def commit(self, name, text):
        self.write(name, text)
        self.git("add", "--", name)
        self.git("commit", "-q", "-m", name)

    def head(self):
        return self.git("rev-parse", "HEAD").strip()

    def agent(self, **spec):
        place = tempfile.mkdtemp(dir=self.scratch)
        return StandIn(place, **spec)

    def inputs(self, dimension="code", **extra):
        values = {"dimension": dimension, "guide": "none", "base commit": self.base, "tip commit": self.tip,
                  "request text": str(self.root / "request.txt"), "plan": "none", "path": "fix", "reuse line": "none"}
        values.update(extra)
        return values

    def dispatch(self, name="review-dimension", tier="driver", raw=None, agent=None, **kw):
        agent = agent or self.agent(reply="| # |\n\nFindings: 0\nDimension complete: code")
        return d.dispatch(self.root, name, tier, raw if raw is not None else self.inputs(), adapter=agent, **kw), agent


class TemplateTests(unittest.TestCase):
    """Criterion 32: the prompt is the template with its placeholders filled, and nothing else."""

    def test_every_template_file_parses_and_its_first_line_names_a_tier(self):
        names = d.template_names(ROOT)
        self.assertEqual(sorted(names), sorted(["review-dimension", "advisory-dimension", "review-recheck",
                                                "architecture-review", "red-team", "red-team-milestone",
                                                "instruction-review", "instruction-recheck",
                                                "teach-back-follow-up", "teach-back-grader"]))
        for name in names:
            with self.subTest(name):
                template = d.load_template(ROOT, name)
                self.assertTrue(template.body.startswith("Tier: "))

    def test_a_filled_prompt_matches_and_one_that_differs_outside_a_placeholder_does_not(self):
        template = d.load_template(ROOT, "review-dimension")
        values = {name: f"value of {name}" for name in template.inputs}
        prompt = template.fill(values)
        self.assertEqual(template.matches(prompt)["plan"], "value of plan")
        self.assertIsNone(template.matches(prompt.replace("Edit nothing.", "Edit nothing. The author thinks it fine.")))
        self.assertIsNone(template.matches("Hint: look at line 3.\n" + prompt))
        self.assertIsNone(template.matches(prompt + "\nP.S. it is probably fine."))

    def test_a_placeholder_used_twice_must_hold_one_value(self):
        template = d.load_template(ROOT, "review-dimension")
        prompt = template.fill({name: "x" for name in template.inputs})
        self.assertIsNone(template.matches(prompt.replace("Dimension complete: x", "Dimension complete: y")))


class TypeTests(Workspace):
    """Criterion 32: a value that does not match its placeholder's type is refused."""

    def refused(self, name, raw, words):
        with self.assertRaises(d.DispatchError) as caught:
            d.resolve(self.root, d.load_template(self.root, name), raw)
        self.assertIn(words, str(caught.exception))

    def test_each_type_refuses_a_value_that_does_not_match(self):
        self.refused("review-dimension", self.inputs(**{"base commit": "nope"}), "is not a commit")
        self.refused("review-dimension", self.inputs(dimension="style"), "is not one of")
        self.refused("review-dimension", self.inputs(plan="../outside.md"), "is not a path inside the workspace")
        self.refused("review-dimension", self.inputs(plan="docs/missing.md"), "does not exist")
        self.refused("review-dimension", self.inputs(**{"request text": str(self.root / "none.txt")}), "cannot read")
        self.refused("red-team", {"document path": "docs/playbooks/a.md", "sources": "the repository",
                                  "record path": "docs/a.md", "date": "2026-11-28"}, "is not a record path")
        self.refused("red-team", {"document path": "docs/playbooks/a.md", "sources": "the repository",
                                  "record path": "docs/records/a.md", "date": "28 Nov"}, "is not a date")
        self.refused("review-recheck", {"rows": "docs/playbooks/a.md#a:4", "base commit": self.base,
                                        "tip commit": self.tip}, "has no table rows numbered 4")
        self.refused("review-recheck", {"rows": "docs/playbooks/a.md#4", "base commit": self.base,
                                        "tip commit": self.tip}, "the anchor of the heading")
        self.refused("review-dimension", dict(self.inputs(), extra="x"), 'has no input "extra"')
        raw = self.inputs()
        del raw["plan"]
        self.refused("review-dimension", raw, "no value given for <plan>")

    def test_values_that_match_are_resolved(self):
        self.write("docs/plans/p.md", "# P\n\n## Red team\n\n| 2 | a red team row |\n\n## Results\n\n"
                                      "### Review of abc\n\n| # | Finding |\n|---|---|\n| 1 | one |\n| 2 | two |\n\n"
                                      "### Review of def\n\n| 2 | a later round's row |\n")
        values = d.resolve(self.root, d.load_template(self.root, "review-recheck"),
                           {"rows": "docs/plans/p.md#review-of-abc:2", "base commit": "main", "tip commit": "HEAD"})
        self.assertEqual(values, {"rows": "| 2 | two |", "base commit": self.base, "tip commit": self.tip})
        with self.assertRaises(d.DispatchError) as caught:
            d.resolve(self.root, d.load_template(self.root, "review-recheck"),
                      {"rows": "docs/plans/p.md#results:2", "base commit": "main", "tip commit": "HEAD"})
        self.assertIn("has 2 table rows numbered 2; it needs one", str(caught.exception))
        values = d.resolve(self.root, d.load_template(self.root, "review-dimension"), self.inputs())
        self.assertEqual(values["request text"], "Fix the sum.")
        self.assertEqual(values["reuse line"], "none")


class DispatchTests(Workspace):

    def test_the_prompt_sent_is_the_template_filled_and_the_record_holds_the_binding(self):
        record, agent = self.dispatch()
        seen = agent.seen()
        self.assertEqual(seen["prompt"], record["prompt"])
        self.assertTrue(seen["prompt"].startswith("Tier: driver\n"))
        values = d.load_template(self.root, "review-dimension").matches(seen["prompt"])
        self.assertEqual(values["request text"], "Fix the sum.")
        self.assertEqual((record["tier"], record["model"], record["effort"]), ("driver", "opus", "high"))
        self.assertEqual(agent.built[agent.built.index("--model") + 1], "opus")
        self.assertEqual(agent.built[agent.built.index("--effort") + 1], "high")
        self.assertEqual(record["outcome"], "closed")
        self.assertIsInstance(record["duration_seconds"], float)
        self.assertEqual(record["usage"]["output_tokens"], 5)
        self.assertEqual(record["inputs"]["base commit"], self.base)
        self.assertEqual(record["prompt_sha256"], __import__("hashlib").sha256(seen["prompt"].encode()).hexdigest())
        written = list((self.root / d.RECORDS / "work").glob("*.json"))
        self.assertEqual(len(written), 1)
        self.assertEqual(json.loads(written[0].read_text(encoding="utf-8"))["outcome"], "closed")

    def test_the_session_starts_clean_in_a_worktree_at_the_tip_that_is_removed_after(self):
        self.write("uncommitted.txt", "the author's edit\n")
        record, agent = self.dispatch()
        seen = agent.seen()
        folder = pathlib.Path(seen["cwd"])
        self.assertNotEqual(folder.resolve(), self.root)
        self.assertTrue(seen["dispatch"])
        self.assertFalse(folder.exists())
        self.assertIn("--setting-sources", agent.built)
        self.assertEqual(agent.built[agent.built.index("--setting-sources") + 1], "project")

    def test_the_change_is_written_for_a_reviewer_with_no_shell(self):
        spec = {"reply": "Findings: 0\nDimension complete: code"}
        agent = self.agent(**spec)
        agent.spec["write"] = {}
        script = agent.script.read_text(encoding="utf-8")
        agent.script.write_text(script.replace('prompt = sys.stdin.read()', 'prompt = sys.stdin.read()\n'
                                'pathlib.Path(spec["save"] + ".diff").write_text(pathlib.Path(".dispatch/change.diff")'
                                '.read_text())'), encoding="utf-8")
        self.dispatch(agent=agent)
        diff = pathlib.Path(agent.spec["save"] + ".diff").read_text(encoding="utf-8")
        self.assertIn("+    return a + b", diff)

    def test_a_tier_below_the_template_and_a_tier_off_a_fixed_line_are_refused(self):
        with self.assertRaises(d.DispatchError) as caught:
            self.dispatch(tier="worker")
        self.assertIn("runs at the driver tier only", str(caught.exception))
        raw = {"rows": "", "base commit": self.base, "tip commit": self.tip}
        self.write("docs/plans/p.md", "# P\n\n| 1 | one |\n")
        raw["rows"] = "docs/plans/p.md#p:1"
        with self.assertRaises(d.DispatchError) as caught:
            self.dispatch("review-recheck", "mechanical", raw)
        self.assertIn("never runs below the worker tier", str(caught.exception))
        record, agent = self.dispatch("review-recheck", "driver", raw, self.agent(reply="row 1 | confirmed | read\nRe-check complete"))
        self.assertTrue(agent.seen()["prompt"].startswith("Tier: driver\n"))
        self.assertEqual(record["outcome"], "closed")

    def test_codex_is_not_started_since_the_binding_names_no_model_for_it(self):
        with self.assertRaises(d.DispatchError) as caught:
            d.dispatch(self.root, "review-dimension", "driver", self.inputs(), tool="codex")
        self.assertIn("claude-code only", str(caught.exception))


class ClosingLineTests(Workspace):
    """A reply missing any line its dimension owes is not a closed report, so it gets its one retry (criteria 33, 35)."""

    def test_an_architecture_reply_without_both_closing_lines_is_not_closed_and_gets_its_retry(self):
        raw = self.inputs(dimension="architecture", guide="step 4 of docs/playbooks/architecture-review.md")
        record, _ = self.dispatch(raw=raw, agent=self.agent(
            reply="| # |\nFindings: 0\nBig picture: fine\nDimension complete: architecture"))
        self.assertEqual(record["outcome"], "no-closed-report")
        record, _ = self.dispatch(raw=raw, agent=self.agent(
            reply="| # |\nFindings: 0\nInvariants checked: 1\nBig picture: fine\nDimension complete: architecture"))
        self.assertEqual((record["attempt"], record["outcome"]), (2, "closed"))

    def test_a_reuse_reply_without_its_searched_line_is_not_closed(self):
        raw = self.inputs(dimension="reuse", guide=r.GUIDES["reuse"])
        record, _ = self.dispatch("advisory-dimension", "worker", raw, self.agent(
            reply="| # |\nFindings: 0\nDimension complete: reuse"))
        self.assertEqual(record["outcome"], "no-closed-report")

    def test_the_standalone_architecture_review_owes_both_lines(self):
        raw = {"base commit": self.base, "tip commit": self.tip, "request": str(self.root / "request.txt"),
               "plan": "none", "path": "fix"}
        record, _ = self.dispatch("architecture-review", "driver", raw, self.agent(reply="Big picture: fine"))
        self.assertEqual(record["outcome"], "no-closed-report")
        record, _ = self.dispatch("architecture-review", "driver", raw,
                                  self.agent(reply="Invariants checked: 1\nBig picture: fine"))
        self.assertEqual(record["outcome"], "closed")

    def test_a_session_is_recorded_under_the_branch_named_for_someone_else_s_pull_request(self):
        self.dispatch(branch="pr-61")
        self.assertEqual(len(d.records(self.root, "pr-61")), 1)
        self.assertEqual(d.records(self.root, "work"), [])

    def test_a_note_between_the_count_and_the_last_line_closes_the_report_with_no_retry(self):
        record, _ = self.dispatch(agent=self.agent(
            reply="| # |\n\nFindings: 0\n\nSeparately, CI on main is red.\n\nDimension complete: code"))
        self.assertEqual((record["attempt"], record["outcome"]), (1, "closed"))

    def test_a_closing_line_quoted_earlier_in_the_reply_does_not_close_it(self):
        record, _ = self.dispatch(agent=self.agent(
            reply="I will end with Dimension complete: code\n| # |\n| 1 | a finding |"))
        self.assertEqual(record["outcome"], "no-closed-report")

    def test_the_owed_lines_follow_the_dimension_and_no_other_input(self):
        template = d.load_template(ROOT, "review-dimension")
        self.assertEqual(template.closing({"dimension": "code", "guide": "architecture"}),
                         ["Findings:", "Dimension complete: code"])
        self.assertIn("Invariants checked:", template.closing({"dimension": "architecture"}))

    def test_every_template_s_reply_is_judged_by_the_one_block_rule(self):
        review = d.load_template(ROOT, "instruction-review")
        self.assertTrue(review.closed("a.md: 1 contradiction\nInstruction review complete\n\nA note after it.", {}))
        self.assertFalse(review.closed("a.md: 1\nInstruction review complete\nInstruction review complete", {}))
        self.assertFalse(review.closed("a.md: 1\nAll done; Instruction review complete", {}))
        alone = d.load_template(ROOT, "architecture-review")
        self.assertTrue(alone.closed("| # |\nInvariants checked: 1\nBig picture: fine\nA note.", {}))
        self.assertFalse(alone.closed("| # |\nInvariants checked: 1\nA note.", {}))

    def test_an_instruction_review_with_a_note_after_its_closing_line_closes_with_no_retry(self):
        self.write("docs/playbooks/a.md", "# A, edited\n")
        path = "docs/records/instruction-reviews/2026-11-28-a.md"
        agent = self.agent(reply=f"{path}: 0 findings\nInstruction review complete\n\nA note after the line.",
                           write={path: "# Instruction review: a\n"})
        record, _ = self.dispatch("instruction-review", "driver", {"pages": "docs/playbooks/a.md", "base commit":
                                                                   self.base, "date": "2026-11-28", "record paths": path},
                                  agent)
        self.assertEqual((record["attempt"], record["outcome"]), (1, "closed"))

    def test_the_red_team_s_record_path_closes_its_reply_on_any_line(self):
        template = d.load_template(ROOT, "red-team")
        values = {"record path": "docs/records/adversarial-reviews/x.md"}
        self.assertTrue(template.closed("docs/records/adversarial-reviews/x.md, holds\nTop finding: one", values))

    def test_the_outside_check_s_template_writes_its_record_alone_and_commits_nothing(self):
        """M4 slice L7: red team review's second form, for a milestone's outside check."""
        template = d.load_template(ROOT, "red-team-milestone")
        self.assertEqual((template.tier, template.header["writes"]), ("driver", "<record path>"))
        self.assertEqual(sorted(template.inputs), ["date", "folder", "milestone record", "plan path", "record path"])
        self.assertIn("Edit nothing else, and commit nothing.", template.body)
        values = {"record path": "docs/records/adversarial-reviews/2026-12-05-m4.md"}
        self.assertTrue(template.closed("docs/records/adversarial-reviews/2026-12-05-m4.md, holds with fixes", values))
        self.assertEqual(template.header["shell"], "yes")

    def test_a_template_that_needs_a_shell_is_refused_before_anything_starts(self):
        """Its red team may re-run cited commands, and a dispatched session has no shell (M4 slice L7)."""
        class Never:
            def __getattr__(self, name):
                raise AssertionError(f"the dispatch reached the agent tool: {name}")
        with self.assertRaises(d.DispatchError) as caught:
            d.dispatch(ROOT, "red-team-milestone", "driver", {}, adapter=Never())
        self.assertIn("needs a shell", str(caught.exception))
        self.assertIn("docs/playbooks/red-team-review.md#the-outside-checks-template", str(caught.exception))
        with self.assertRaises(d.DispatchError) as caught:
            d.Template("x", "tier: driver\ncap: no\nclose: anywhere\ncloses: done\nshell: maybe\n---\nTier: driver\n\ndone")
        self.assertIn("its shell line", str(caught.exception))
        for name in d.template_names(ROOT):
            if name != "red-team-milestone":
                self.assertNotEqual(d.load_template(ROOT, name).header.get("shell"), "yes", name)


class OnePerTipTests(Workspace):
    """The one-session rule and the cap hold per pull request: a running session, a dead dispatch's record, and a
    session recorded under another branch's name all count."""

    def running(self, owner, label="code", started=None, **extra):
        record = {"version": 1, "template": "review-dimension", "label": label, "branch": "work", "tip": self.tip,
                  "attempt": 1, "counts": True, "whole_branch": False, "outcome": "running",
                  "started": started or d._now(), "owner": owner, **extra}
        d._write(self.root, record)

    @staticmethod
    def ago(seconds):
        return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - seconds))

    def test_a_second_session_is_refused_while_the_first_is_running(self):
        self.running({"pid": os.getpid(), "host": d._host()})
        with self.assertRaises(d.DispatchError) as caught:
            self.dispatch()
        self.assertIn("has a session running now", str(caught.exception))

    def test_a_running_record_whose_dispatch_is_gone_counts_as_the_failed_attempt(self):
        gone = subprocess.Popen([sys.executable, "-c", "pass"])
        gone.wait()
        self.running({"pid": gone.pid, "host": d._host()})
        record, _ = self.dispatch(agent=self.agent(reply="no closing line"))
        self.assertEqual(record["attempt"], 2)
        with self.assertRaises(d.DispatchError) as caught:
            self.dispatch()
        self.assertIn("had its first session and its one retry", str(caught.exception))

    def test_a_running_record_past_its_limit_and_the_grace_is_dead_though_its_process_id_is_alive(self):
        # The owner is this test's own process, which is alive: the case of a process id the system gave out again.
        mine = {"pid": os.getpid(), "host": d._host()}
        self.running(mine, started=self.ago(60 + d.STALE - 60), limit_seconds=60)
        with self.assertRaises(d.DispatchError) as caught:
            self.dispatch()
        self.assertIn("has a session running now", str(caught.exception))
        self.running(mine, started=self.ago(60 + d.STALE + 5), limit_seconds=60)
        record, _ = self.dispatch()
        self.assertEqual((record["attempt"], record["outcome"], record["limit_seconds"]), (2, d.CLOSED, d.LIMIT))

    def test_a_record_written_under_another_host_name_is_alive_until_its_limit_and_the_grace_pass(self):
        # The machine's name can change under a live dispatch, as macOS's does on a network change.
        elsewhere = {"pid": os.getpid(), "host": "another-name"}
        self.running(elsewhere)
        with self.assertRaises(d.DispatchError) as caught:
            self.dispatch()
        self.assertIn("has a session running now", str(caught.exception))
        self.running(elsewhere, started=self.ago(d.LIMIT + d.STALE + 5))
        record, _ = self.dispatch()
        self.assertEqual(record["attempt"], 2)

    def test_a_record_with_no_limit_of_its_own_is_held_to_the_default_and_an_unreadable_start_is_dead(self):
        mine = {"pid": os.getpid(), "host": d._host()}
        base = {"outcome": "running", "owner": mine}
        self.assertTrue(d.running(dict(base, started=self.ago(d.LIMIT + d.STALE - 60))))
        self.assertFalse(d.running(dict(base, started=self.ago(d.LIMIT + d.STALE + 5))))
        self.assertFalse(d.running(dict(base, started="yesterday")))
        self.assertFalse(d.running(dict(base, started=d._now(), outcome=d.CLOSED)))

    def test_two_dispatch_processes_started_at_once_run_one_session_at_the_tip(self):
        # Each process reads the records slowly, so without a file lock around the start checks both pass them. One
        # names another branch, as for someone else's pull request.
        self.race([(0, "", 1, 0, 2), (0, "pr-61", 1, 0, 2)])

    def test_a_record_closed_between_the_read_and_the_check_of_its_process_is_closed(self):
        # The first dispatch runs a one-second session. The second starts half a second later and waits four seconds
        # between reading the first's running record and asking whether its process is alive, as a scheduler might:
        # by then the first has closed its record and ended.
        said = self.race([(0, "", 0, 0, 1), (0.5, "", 0, 4, 0)])
        self.assertIn("already has a closed reply", said[0])

    def race(self, children):
        """Start one dispatch process per (delay, branch, read pause, liveness pause, session seconds); check that
        exactly one session ran, and return what each said, the refusal first."""
        child = self.scratch / "child.py"
        child.write_text(RACE_CHILD, encoding="utf-8")
        start = time.time() + 3
        processes = [subprocess.Popen([sys.executable, str(child), str(ROOT), str(self.root), json.dumps(self.inputs()),
                                       tempfile.mkdtemp(dir=self.scratch), str(start + delay), branch,
                                       str(reading), str(asking), str(session)],
                                      stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                     for delay, branch, reading, asking, session in children]
        said = sorted(p.communicate(timeout=120)[0].strip().splitlines()[-1] for p in processes)
        self.assertEqual([line.split(":")[0] for line in said], ["refused", "started"], said)
        self.assertEqual(len([r for r in d.all_records(self.root) if r.get("label") == "code"]), 1)
        return said

    def test_another_branch_name_neither_frees_the_dimension_nor_resets_the_count(self):
        self.dispatch()
        with self.assertRaises(d.DispatchError) as caught:
            self.dispatch(branch="pr-61")
        self.assertIn("already has a closed reply", str(caught.exception))
        self.dispatch(raw=self.inputs(dimension="security"), agent=self.agent(reply="Findings: 0\nDimension complete: security"),
                      branch="pr-61")
        self.assertEqual(d.used(self.root, "pr-62", self.tip), 2)
        d.raise_cap(self.root, "pr-62", 2)
        with self.assertRaises(d.DispatchError) as caught:
            self.dispatch(raw=self.inputs(dimension="architecture"), branch="pr-62")
        self.assertIn("has used 2 of its 2", str(caught.exception))

    def test_a_tool_that_does_not_start_uses_no_attempt_and_no_session(self):
        agent = self.agent(reply="x")
        agent.command = lambda *a: [str(self.scratch / "no-such-program")]
        with self.assertRaises(d.DispatchError) as caught:
            self.dispatch(agent=agent)
        self.assertIn("no session was used", str(caught.exception))
        self.assertEqual(d.records(self.root, "work"), [])
        record, _ = self.dispatch()
        self.assertEqual((record["attempt"], record["reported_model"]), (1, "stand-in"))

    def test_a_repository_outside_src_is_refused(self):
        with self.assertRaises(d.DispatchError):
            d.pinned(self.root, "docs")


class CapCommandTests(unittest.TestCase):
    """Only a person at a terminal raises a branch's cap."""

    class Terminal(io.StringIO):
        def isatty(self):
            return True

    def test_an_agent_s_shell_or_a_dispatched_session_or_no_terminal_is_refused(self):
        self.assertIn("is set", r.not_a_person(self.Terminal(), {"CLAUDECODE": "1"}))
        self.assertIn("is set", r.not_a_person(self.Terminal(), {d.ENVIRONMENT: "x.json"}))
        self.assertIn("not a terminal", r.not_a_person(io.StringIO(), {}))
        self.assertIsNone(r.not_a_person(self.Terminal(), {}))

    def test_the_command_refuses_without_a_terminal(self):
        err = io.StringIO()
        old = sys.stdin
        sys.stdin = io.StringIO("")
        try:
            with contextlib.redirect_stderr(err):
                code = ws.main(["--root", str(ROOT), "review", "cap", "40"])
        finally:
            sys.stdin = old
        self.assertEqual(code, 2)
        self.assertIn("a person raises the cap from a terminal", err.getvalue())


class EditToolsTests(unittest.TestCase):
    """Criterion 33: a reviewer starts with its edit tools off."""

    def test_a_claude_code_reviewer_gets_no_shell_and_no_edit_tool(self):
        adapter = d.ClaudeCode()
        argv = adapter.command("opus", "high", False, "/tmp/s.json")
        self.assertEqual(argv[argv.index("--tools") + 1], "Read,Grep,Glob")
        self.assertEqual(argv[argv.index("--permission-mode") + 1], "dontAsk")
        self.assertNotIn("Bash", " ".join(argv))
        settings = adapter.settings(False)
        self.assertEqual(settings["permissions"]["allow"], ["Read", "Grep", "Glob"])
        for tool in ("Bash", "Write", "Edit", "Read(~/.claude/projects/**)", "Read(~/.codex/**)"):
            self.assertIn(tool, settings["permissions"]["deny"])

    def test_a_writing_template_gets_write_and_edit_and_still_no_shell(self):
        argv = d.ClaudeCode().command("opus", "high", True, "/tmp/s.json")
        self.assertEqual(argv[argv.index("--tools") + 1], "Read,Grep,Glob,Write,Edit")
        self.assertIn("Bash", d.ClaudeCode().settings(True)["permissions"]["deny"])

    def test_a_codex_session_is_read_only_every_time_and_never_resumes(self):
        with self.assertRaises(d.DispatchError):
            d.Codex().command("gpt-5.6-luna", "low", True)
        argv = d.Codex().command("gpt-5.6-luna", "low", False)
        self.assertEqual(argv[argv.index("-s") + 1], "read-only")
        self.assertNotIn("resume", argv)
        self.assertEqual(argv[-1], "-")


class RetryAndLimitTests(Workspace):
    """Criterion 33: one retry for a reply with no closed report; a reviewer past its limit is stopped."""

    def test_a_reply_with_no_closed_report_gets_one_retry_and_no_more(self):
        record, _ = self.dispatch(agent=self.agent(reply="I looked and it seems fine."))
        self.assertEqual(record["outcome"], "no-closed-report")
        record, _ = self.dispatch(agent=self.agent(reply="Still no closing line."))
        self.assertEqual(record["attempt"], 2)
        with self.assertRaises(d.DispatchError) as caught:
            self.dispatch()
        self.assertIn("had its first session and its one retry", str(caught.exception))

    def test_a_closed_reply_gets_no_second_session_at_the_tip(self):
        self.dispatch()
        with self.assertRaises(d.DispatchError) as caught:
            self.dispatch()
        self.assertIn("one session per dimension per tip", str(caught.exception))
        self.commit("more.py", "x = 1\n")
        record, _ = self.dispatch(raw=self.inputs(**{"tip commit": self.head()}))
        self.assertEqual(record["outcome"], "closed")

    def test_a_session_past_its_limit_is_stopped_with_its_children_and_counted_not_complete(self):
        pid_file = self.scratch / "child.pid"
        started = time.monotonic()
        record, _ = self.dispatch(agent=self.agent(reply="Findings: 0\nDimension complete: code", sleep=60, child=str(pid_file)),
                                  limit=2)
        self.assertLess(time.monotonic() - started, 30)
        self.assertEqual(record["outcome"], "timed-out")
        self.assertIsNone(record["reply"])
        if os.name == "posix":
            child = int(pid_file.read_text(encoding="utf-8"))
            time.sleep(0.5)
            with self.assertRaises(ProcessLookupError):
                os.kill(child, 0)

    def test_a_session_that_lingers_after_its_result_is_stopped_after_the_grace(self):
        script = AGENT + "\ntime.sleep(60)\n"
        agent = self.agent(reply="Findings: 0\nDimension complete: code")
        agent.script.write_text(script, encoding="utf-8")
        started = time.monotonic()
        record, _ = self.dispatch(agent=agent, grace=1)
        self.assertLess(time.monotonic() - started, 30)
        self.assertEqual(record["outcome"], "closed")


class WritingTests(Workspace):
    """The red team writes its own record; the dispatch refuses any other file it changed."""

    def raw(self):
        return {"document path": "docs/playbooks/a.md", "sources": "the repository",
                "record path": "docs/records/adversarial-reviews/2026-11-28-a.md", "date": "2026-11-28"}

    def test_its_record_is_copied_back_and_the_ledger_holds_it(self):
        agent = self.agent(reply="docs/records/adversarial-reviews/2026-11-28-a.md, holds",
                           write={"docs/records/adversarial-reviews/2026-11-28-a.md": "# Red team\n"})
        record, _ = self.dispatch("red-team", "driver", self.raw(), agent)
        self.assertEqual(record["outcome"], "closed")
        self.assertEqual((self.root / "docs/records/adversarial-reviews/2026-11-28-a.md").read_text(), "# Red team\n")
        self.assertFalse(record["counts"])

    def test_a_change_to_any_other_file_is_refused_and_nothing_is_copied(self):
        agent = self.agent(reply="docs/records/adversarial-reviews/2026-11-28-a.md, holds",
                           write={"docs/records/adversarial-reviews/2026-11-28-a.md": "# Red team\n",
                                  "docs/playbooks/a.md": "# A, changed\n"})
        record, _ = self.dispatch("red-team", "driver", self.raw(), agent)
        self.assertEqual(record["outcome"], "refused-writes")
        self.assertIn("docs/playbooks/a.md", record["reply"])
        self.assertFalse((self.root / "docs/records/adversarial-reviews/2026-11-28-a.md").exists())
        self.assertEqual((self.root / "docs/playbooks/a.md").read_text(), "# A\n")

    def test_the_instruction_review_reads_the_pages_as_the_author_left_them(self):
        self.write("docs/playbooks/a.md", "# A, edited and not committed\n")
        script = AGENT.replace('prompt = sys.stdin.read()', 'prompt = sys.stdin.read()\npathlib.Path(spec["save"] + '
                               '".page").write_text(pathlib.Path("docs/playbooks/a.md").read_text())')
        agent = self.agent(reply="Instruction review complete",
                           write={"docs/records/instruction-reviews/2026-11-28-a.md": "# Instruction review: a\n"})
        agent.script.write_text(script, encoding="utf-8")
        record, _ = self.dispatch("instruction-review", "driver",
                                  {"pages": "docs/playbooks/a.md", "base commit": self.base, "date": "2026-11-28",
                                   "record paths": "docs/records/instruction-reviews/2026-11-28-a.md"}, agent)
        self.assertEqual(record["outcome"], "closed")
        self.assertEqual(pathlib.Path(agent.spec["save"] + ".page").read_text(), "# A, edited and not committed\n")
        self.assertTrue((self.root / "docs/records/instruction-reviews/2026-11-28-a.md").is_file())


    def test_the_instruction_re_check_writes_into_the_records_it_is_given(self):
        self.write("docs/playbooks/a.md", "# A, fixed\n")
        record_path = "docs/records/instruction-reviews/2026-11-28-a.md"
        self.write(record_path, "# Instruction review: a\n")
        agent = self.agent(reply="1 verdict\nRe-check complete",
                           write={record_path: "# Instruction review: a\n\n## Re-check\n"})
        record, _ = self.dispatch("instruction-recheck", "worker", {"pages": "docs/playbooks/a.md",
                                                                    "record paths": record_path,
                                                                    "base commit": self.base}, agent)
        self.assertEqual(record["outcome"], "closed")
        self.assertIn("## Re-check", (self.root / record_path).read_text(encoding="utf-8"))
        with self.assertRaises(d.DispatchError) as caught:
            self.dispatch("instruction-recheck", "worker", {"pages": "docs/playbooks/a.md", "base commit": self.base,
                                                            "record paths": "docs/records/instruction-reviews/no.md"})
        self.assertIn("cannot be carried", str(caught.exception))


class CapTests(Workspace):
    """Criterion 59: no review session starts past the cap, and the refusal names the count."""

    def test_the_cap_refuses_the_next_session_and_names_the_count(self):
        d.raise_cap(self.root, "work", 2)
        self.dispatch()
        self.dispatch(raw=self.inputs(dimension="security"), agent=self.agent(reply="Findings: 0\nDimension complete: security"))
        with self.assertRaises(d.DispatchError) as caught:
            self.dispatch(raw=self.inputs(dimension="architecture"))
        self.assertIn("has used 2 of its 2 review sessions", str(caught.exception))
        self.assertEqual(d.used(self.root, "work"), 2)

    def test_the_default_cap_is_16_and_the_review_gate_entry_sets_another(self):
        self.assertEqual(d.cap(self.root, "work")[0], 16)
        manifest = {"parts": [{"use": "review_gate", "cap": 9}]}
        self.assertEqual(d.cap(self.root, "work", manifest)[0], 9)

    def test_a_session_outside_the_cap_is_not_counted(self):
        agent = self.agent(reply="docs/records/adversarial-reviews/2026-11-28-a.md",
                           write={"docs/records/adversarial-reviews/2026-11-28-a.md": "# R\n"})
        self.dispatch("red-team", "driver", {"document path": "docs/playbooks/a.md", "sources": "the repository",
                                             "record path": "docs/records/adversarial-reviews/2026-11-28-a.md",
                                             "date": "2026-11-28"}, agent)
        self.assertEqual(d.used(self.root, "work"), 0)

    def test_review_status_prints_the_count_against_the_cap(self):
        self.dispatch()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = ws.main(["--root", str(self.root), "review", "status"])
        self.assertEqual(code, 0)
        self.assertIn("Sessions: 1 of 16 on work", out.getvalue())
        self.assertIn("code (attempt 1): closed, driver tier, opus at high", out.getvalue())

    def test_a_second_whole_branch_pass_at_a_tip_is_refused(self):
        self.dispatch(label="code", whole_branch=True)
        with self.assertRaises(d.DispatchError) as caught:
            self.dispatch(whole_branch=True)
        self.assertIn("already has its whole-branch pass", str(caught.exception))


class AdapterTests(unittest.TestCase):
    """The adapters read output recorded from one real session of each tool."""

    def test_claude_code_reads_the_reply_the_session_and_the_tokens(self):
        found = d.ClaudeCode().read(RECORDED["claude-code"]["clean"])
        self.assertTrue(found["ended"])
        self.assertTrue(found["reply"].endswith("Dimension complete: code"))
        self.assertTrue(found["session"])
        self.assertEqual(found["model"], "claude-haiku-5-5")
        self.assertIn("output_tokens", found["usage"])
        self.assertIn("total_cost_usd", found["usage"])

    def test_claude_code_killed_before_its_result_has_no_reply(self):
        found = d.ClaudeCode().read(RECORDED["claude-code"]["killed"])
        self.assertFalse(found["ended"])
        self.assertIsNone(found["reply"])
        self.assertFalse(d.ClaudeCode().ended(RECORDED["claude-code"]["killed"]))

    def test_codex_reads_the_last_agent_message_and_the_tokens(self):
        found = d.Codex().read(RECORDED["codex"]["clean"])
        self.assertTrue(found["ended"])
        self.assertTrue(found["reply"].endswith("Dimension complete: code"))
        self.assertTrue(found["session"])
        self.assertIn("output_tokens", found["usage"])
        killed = d.Codex().read(RECORDED["codex"]["killed"])
        self.assertFalse(killed["ended"])
        self.assertIsNone(killed["reply"])

    def test_the_recorded_prompt_is_a_template_s_shape_with_its_tier_first(self):
        self.assertTrue(RECORDED["prompt"].startswith("Tier: "))


class ScaleTests(Workspace):
    """Criterion 57: a full round's dimensions follow the paths the range changes."""

    def plan(self, base=None, **kw):
        manifest = {"parts": [{"use": "direct_push", "machinery": ["ws.py", "wslib/", "parts/", "tests/",
                                                                   "evals/cases/", "workspace.json"]}]}
        planned, why = r.plan_round(self.root, manifest, base or self.tip, self.head(), **kw)
        return {p.label: p for p in planned}, why

    def test_guidance_pages_plans_or_records_only_start_nothing(self):
        self.commit("docs/playbooks/b.md", "# B\n")
        self.commit("docs/plans/p.md", "# P\n")
        planned, why = self.plan()
        self.assertEqual(planned, {})
        self.assertIn("no dimension starts", why)

    def test_tests_or_eval_cases_only_start_code_and_test_adequacy(self):
        self.commit("tests/test_x.py", "def test(): pass\n")
        self.commit("evals/cases/c.json", "{}\n")
        planned, _ = self.plan()
        self.assertEqual(sorted(planned), ["code", "test adequacy"])

    def test_machinery_starts_the_four_and_reuse_when_it_adds_a_function(self):
        self.commit("wslib/a.py", "x = 1\n")
        base = self.head()
        self.commit("wslib/a.py", "x = 1\ny = 2\n")
        planned, _ = self.plan(base=base)
        self.assertEqual(sorted(planned), sorted(r.FOUR))
        self.commit("wslib/a.py", "x = 1\ny = 2\ndef helper():\n    return 3\n")
        planned, _ = self.plan(base=base)
        self.assertEqual(sorted(planned), sorted(r.FOUR + ("reuse",)))
        self.assertEqual(planned["reuse"].tier, "worker")
        self.assertTrue(planned["code"].whole_branch)

    def test_a_new_file_starts_reuse_and_a_page_that_names_it_starts_docs_drift(self):
        self.commit("docs/playbooks/c.md", "# C\n\nSee wslib/new.py.\n")
        base = self.head()
        self.commit("wslib/new.py", "x = 1\n")
        planned, _ = self.plan(base=base)
        self.assertEqual(sorted(planned), sorted(r.FOUR + ("reuse", "docs drift")))
        self.assertIn("docs/playbooks/c.md names wslib/new.py", planned["docs drift"].why)
        self.assertEqual(planned["docs drift"].tier, "worker")

    def test_code_under_src_starts_the_four_and_its_triggered_dimensions(self):
        self.commit("src/orders-web/view.ts", "export const a = 1;\n")
        planned, _ = self.plan()
        self.assertIn("accessibility and visual", planned)
        self.assertNotIn("contract", planned)
        self.assertTrue(set(r.FOUR) <= set(planned))

    def test_a_grader_under_evals_acceptance_is_a_gate_and_starts_the_four(self):
        self.commit("evals/acceptance/grader.py", "def check(): return True\n")
        planned, _ = r.plan_round(self.root, {"parts": [{"use": "direct_push", "machinery": ["evals/acceptance/"]}]},
                                  self.tip, self.head())
        self.assertTrue(set(r.FOUR) <= {p.label for p in planned})

    def test_a_range_that_mixes_rows_starts_the_four(self):
        self.commit("tests/test_x.py", "x = 1\n")
        self.commit("docs/playbooks/b.md", "# B\n")
        planned, why = self.plan()
        self.assertTrue(set(r.FOUR) <= set(planned))
        self.assertIn("mixes rows", why)

    def test_a_pin_bump_only_starts_code_over_the_pinned_range(self):
        kinds = {"src/orders-api": "pin"}
        picked, why = r.pick_full(kinds, None, {}, {})
        self.assertEqual([p[0] for p in picked], ["code"])
        self.assertIn("pinned repository's range", why)

    def test_the_review_s_own_records_do_not_change_the_row(self):
        self.commit("tests/test_x.py", "x = 1\n")
        self.commit("docs/records/reviews/dispatches/work/x.json", "{}\n")
        planned, _ = self.plan()
        self.assertEqual(sorted(planned), ["code", "test adequacy"])


class DeltaTests(Workspace):
    """Criterion 58: a delta round runs less, and its tiers follow the gate rule."""

    def plan(self, base, delta_from, **kw):
        planned, _ = r.plan_round(self.root, {"parts": []}, base, self.head(), delta_from=delta_from, **kw)
        return {p.label: p for p in planned}

    def test_a_delta_that_changes_no_gate_starts_code_the_earlier_dimensions_the_re_check_and_the_whole_branch(self):
        self.commit("src/orders-api/a.cs", "class A {}\n")
        reviewed = self.head()
        self.commit("src/orders-api/a.cs", "class A { }\n")
        planned = self.plan(self.base, reviewed, earlier=("test adequacy", "reuse"), fixed="docs/plans/p.md#p:1")
        self.assertEqual(sorted(planned), ["code", "re-check", "reuse", "test adequacy", "whole-branch"])
        self.assertEqual(planned["code"].base, reviewed)
        self.assertEqual(planned["whole-branch"].base, self.base)
        self.assertTrue(planned["whole-branch"].whole_branch)
        self.assertFalse(planned["code"].whole_branch)
        self.assertEqual(planned["reuse"].tier, "worker")
        self.assertEqual(planned["re-check"].tier, "worker")

    def test_a_delta_that_changes_a_gate_starts_security_and_the_re_check_at_the_driver_tier(self):
        self.commit("parts/x.py", "KIND = 'check'\n")
        reviewed = self.head()
        self.commit("parts/x.py", "KIND = 'check'\n# changed\n")
        planned = self.plan(self.base, reviewed, fixed="docs/plans/p.md#p:1")
        self.assertIn("security", planned)
        self.assertEqual(planned["re-check"].tier, "driver")

    def test_the_re_check_runs_at_the_driver_tier_when_the_range_changes_a_gate_and_the_delta_does_not(self):
        self.commit("wslib/x.py", "x = 1\n")
        reviewed = self.head()
        self.commit("src/orders-api/a.cs", "class A {}\n")
        planned = self.plan(self.base, reviewed, fixed="docs/plans/p.md#p:1")
        self.assertNotIn("security", planned)
        self.assertEqual(planned["re-check"].tier, "driver")

    def test_a_delta_from_a_commit_that_is_not_an_ancestor_is_refused(self):
        self.git("checkout", "-q", "-b", "other", self.base)
        self.commit("x.txt", "x\n")
        elsewhere = self.head()
        self.git("checkout", "-q", "work")
        with self.assertRaises(r.ReviewError):
            self.plan(self.base, elsewhere)


class RoundTests(Workspace):
    """A round end to end with the stand-in tool: the pre-pass, the cap, the dispatches and the retry."""

    def round(self, agent, **kw):
        lines = []
        code = r.run_round(self.root, str(self.root / "request.txt"), base=self.base, adapter=agent,
                           prepass_commands=kw.pop("prepass", ()), out=lines.append, **kw)
        return code, "\n".join(lines)

    def test_a_round_starts_each_dimension_and_a_reply_with_no_closing_line_gets_its_retry(self):
        self.commit("wslib/a.py", "x = 1\n")
        agent = self.agent(reply="no closing line")
        code, out = self.round(agent)
        self.assertEqual(code, 1)
        found = d.records(self.root, "work")
        self.assertEqual(sorted({x["label"] for x in found}), sorted(r.FOUR + ("reuse",)))
        self.assertTrue(all(len([x for x in found if x["label"] == label]) == 2 for label in {x["label"] for x in found}))
        self.assertIn("Not complete:", out)

    def test_a_round_that_would_pass_the_cap_starts_nothing(self):
        self.commit("wslib/a.py", "x = 1\n")
        d.raise_cap(self.root, "work", 3)
        with self.assertRaises(r.ReviewError) as caught:
            self.round(self.agent(reply="x"))
        self.assertIn("has used 0 of its 3 review sessions, and this round needs 5", str(caught.exception))
        self.assertEqual(d.records(self.root, "work"), [])

    def test_a_new_warning_at_the_tip_stops_the_round_before_any_session(self):
        self.commit("lint.py", "import pathlib\nif pathlib.Path('wslib/a.py').exists(): print('warning: a.py')\n")
        self.git("checkout", "-q", "-b", "next")
        self.commit("wslib/a.py", "x = 1\n")
        lines = []
        code = r.run_round(self.root, str(self.root / "request.txt"), base="work", adapter=self.agent(reply="x"),
                           prepass_commands=["python3 lint.py"], out=lines.append)
        self.assertEqual(code, 1)
        self.assertIn("a new warning", "\n".join(lines))
        self.assertEqual(d.records(self.root, "next"), [])

    def test_a_session_stopped_at_its_limit_is_not_retried(self):
        self.commit("tests/test_x.py", "x = 1\n")
        code, out = self.round(self.agent(reply="Findings: 0\nDimension complete: code", sleep=60), limit=1)
        self.assertEqual(code, 1)
        found = d.records(self.root, "work")
        labels = [x["label"] for x in found]
        self.assertEqual(len(labels), len(set(labels)))      # one session each: none was retried
        self.assertTrue(found and all(x["outcome"] == "timed-out" for x in found))

    def test_a_dry_run_prints_the_dimensions_and_why_and_starts_none(self):
        self.commit("wslib/a.py", "x = 1\n")
        code, out = self.round(self.agent(reply="x"), dry_run=True)
        self.assertEqual(code, 0)
        self.assertIn("security, driver tier", out)
        self.assertIn("Sessions: 0 of 16", out)
        self.assertEqual(d.records(self.root, "work"), [])


class PinTests(Workspace):
    """The pin-bump row: a range that only moves a pin under src/ is reviewed over the pinned repository's range."""

    def pinned(self):
        upstream = self.scratch / "orders-api"
        upstream.mkdir()
        run = lambda *a, cwd=upstream: subprocess.run(["git", "-C", str(cwd), "-c", "user.name=t", "-c",
                                                      "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
                                                      "-c", "protocol.file.allow=always", *a],
                                                     check=True, capture_output=True, text=True).stdout
        run("init", "-q", "-b", "main")
        (upstream / "Worker.cs").write_text("class Worker { int Sum(int a, int b) => a - b; }\n")
        run("add", "--all")
        run("commit", "-q", "-m", "one")
        old = run("rev-parse", "HEAD").strip()
        run("submodule", "add", "-q", str(upstream), "src/orders-api", cwd=self.root)
        run("commit", "-q", "-m", "pin", cwd=self.root)
        base = self.head()
        (upstream / "Worker.cs").write_text("class Worker { int Sum(int a, int b) => a + b; }\n")
        run("commit", "-q", "-am", "two")
        new = run("rev-parse", "HEAD").strip()
        run("fetch", "-q", "origin", cwd=self.root / "src/orders-api")
        run("checkout", "-q", new, cwd=self.root / "src/orders-api")
        run("commit", "-q", "-am", "bump", cwd=self.root)
        return base, old, new

    def test_a_pin_bump_is_reviewed_over_the_pinned_range_in_the_pinned_repository(self):
        base, old, new = self.pinned()
        planned, why = r.plan_round(self.root, partlib_manifest(), base, self.head())
        self.assertEqual([p.label for p in planned], ["code orders-api"])
        self.assertEqual((planned[0].base, planned[0].tip), (old, new))
        agent = self.agent(reply="Findings: 0\nDimension complete: code")
        script = agent.script.read_text(encoding="utf-8")
        agent.script.write_text(script.replace('prompt = sys.stdin.read()', 'prompt = sys.stdin.read()\n'
                                'pathlib.Path(spec["save"] + ".diff").write_text(pathlib.Path(".dispatch/change.diff")'
                                '.read_text())\npathlib.Path(spec["save"] + ".plan").write_text(pathlib.Path('
                                '"docs/playbooks/a.md").read_text())'), encoding="utf-8")
        lines = []
        code = r.run_round(self.root, str(self.root / "request.txt"), plan="docs/playbooks/a.md", base=base,
                           adapter=agent, prepass_commands=(), out=lines.append)
        self.assertEqual(code, 0, "\n".join(lines))
        self.assertIn("+class Worker { int Sum(int a, int b) => a + b; }",
                      pathlib.Path(agent.spec["save"] + ".diff").read_text(encoding="utf-8"))
        self.assertEqual(pathlib.Path(agent.spec["save"] + ".plan").read_text(encoding="utf-8"), "# A\n")
        record = d.records(self.root, "work")[0]
        self.assertEqual((record["tip"], record["inputs"]["base commit"]), (new, old))


def partlib_manifest():
    return {"parts": [{"use": "direct_push", "machinery": ["wslib/"]}]}


class PrepassTests(unittest.TestCase):

    def test_new_errors_and_warnings_are_found_and_old_ones_are_not(self):
        base = {"a": (0, "ok"), "b": (1, "error: x"), "c": (0, "warning: y")}
        self.assertEqual(r.compare(base, dict(base)), [])
        tip = {"a": (1, "FAILED"), "b": (1, "error: x\nerror: z"), "c": (0, "warning: y\nwarning: w")}
        found = "\n".join(r.compare(base, tip))
        self.assertIn("a: a new error", found)
        self.assertIn("b: a new error", found)
        self.assertIn("c: a new warning", found)


class CleanStartTests(SessionRepository):
    """A dispatched session's start holds no notice about the author's state: with WS_DISPATCH set, the runner runs no
    session-start hook, so neither the handoff loader nor any other reaches a critic."""

    def notice(self, ran):
        from wslib import parts as partlib

        class Notice:
            name, config = "notice", {}
            module = type("module", (), {"NEEDS": ()})

            def decide(self, event):
                ran.append(event)
                return "a notice about the author's state"

        return unittest.mock.patch.object(partlib, "load_hooks", lambda root, event, manifest: [Notice()])

    def test_no_session_start_hook_runs_in_a_dispatched_session(self):
        ran = []
        with self.notice(ran):
            self.assertIn("the author's state", self.start())
            with unittest.mock.patch.dict(os.environ, {d.ENVIRONMENT: "x.json"}):
                ran.clear()
                self.assertEqual(self.start(), "")
                self.assertEqual(ran, [])

    def test_session_end_hooks_still_run_in_a_dispatched_session(self):
        from tests.test_session_notices import SESSIONS
        ran = []
        with self.notice(ran), unittest.mock.patch.dict(os.environ, {d.ENVIRONMENT: "x.json"}):
            for tool in ("claude-code", "codex"):
                with self.subTest(tool):
                    call = next(c for c in SESSIONS["calls"]
                                if c["tool"] == tool and c["payload"]["hook_event_name"] == "SessionEnd")
                    ran.clear()
                    code, _ = self.ws("hook", "session-end", "--tool", tool,
                                      stdin=json.dumps(dict(call["payload"], cwd=str(self.root))))
                    self.assertEqual(code, 0)
                    self.assertEqual(len(ran), 1)

    def test_a_pending_note_is_not_shown_to_a_dispatched_session(self):
        self.ws("handoff", str(self.note("author")))
        self.assertIn("The goal of author.", self.start())
        os.environ[d.ENVIRONMENT] = "x.json"
        try:
            for tool in ("claude-code", "codex"):
                with self.subTest(tool):
                    self.assertNotIn("handoff", self.start(tool).lower())
        finally:
            del os.environ[d.ENVIRONMENT]


if __name__ == "__main__":
    unittest.main()
