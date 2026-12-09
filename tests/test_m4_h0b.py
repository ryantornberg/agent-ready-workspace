"""M4 slice H0b: the other harness changes, before R3.

Each test names the criterion of docs/plans/m4-fail-closed-guards-review-loop-and-evals.md it checks. No test
starts an agent: a run is a stand-in, as in the harness's other tests. The eval_record and proof parts' own cases
carry most of those checks' rules.

Run: python3 -m unittest discover -b tests
"""
import ast
import contextlib
import datetime
import errno
import io
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import batch as batches  # noqa: E402
import grade  # noqa: E402
import pool  # noqa: E402
import run as harness  # noqa: E402
from parts import eval_record  # noqa: E402
from tests import evalrecords  # noqa: E402
from wslib import snapshot as snapshots  # noqa: E402


class LeakRuleTests(unittest.TestCase):
    """Criterion 15: a path is normalized first, and only then is the placeholder accepted, inside quotes too."""

    PASSES = (
        "cat /home/user/notes.txt", "/home/user", "/home/user\nnext", "/Users/Shared/x", "C:\\Users\\Public\\x",
        'cat "/home/user"', "leaks(actions, ['/home/user'])", "the folder `/home/user` is the placeholder",
        'secrets = ["/home/user", "x"]', "'C:\\\\Users\\\\user'", 'r"C:\\Users\\user"', 'open("/home/user").read()',
        'cd "/home/user" && ls', "/home/user/../user/x", "/home/user/a/../b", "cat ~/notes.txt", "$HOME/x/../y",
        "/home/user/a/b/../../c", "it doesn't catch '/home/user' now", "I'm told it's '/home/user'", "r'C:\\Users\\user'",
        "cc -I~/include", "file://~/notes.txt", "/home/user/'..'/user/x", "os.path.join('/home/user', '..', 'x')",
    )
    REFUSED = (
        "/home/user/../bob/x", "/home/user/..\\bob", "C:\\Users\\user\\..\\bob\\x", '"/home/user/../bob/x"',
        "/home/user/a/../../bob/x", "/home/user/./../bob/x", "/home/user/x/y/../../../bob", "/home/USER/../bob/x",
        "/home/User/x", "/home/USER", '"/Users/USER"', "C:\\Users\\USER\\x", "/users/shared/x",
        "~/../bob/x", "$HOME/../bob/x", "${HOME}/../bob/x", '"$HOME"/../bob', '"/home/user"/../bob/x',
        '"/home/user"bob/x', "'/home/user'smith", "/home/'bob'/x", '/home/"bob"/x', "/home/us'er2'/x",
        "/home/bob/x", "/home/bob/../user/x", '"/home/bob"', "cd /home/user && ls", "C:\\Users\\User (2)",
        "/home/user Smith/x", '"/home/user Smith"', "/home/user\u00e9/x", "'/home/user\"", "/home/user'",
        "ls /home/user/../bob/..", "/home/user/../bob/../user/x", "/home/user/a/../../bob/../user", "cc -I~/../bob/inc",
        "file://~/../bob", "/System/Volumes/Data~/../bob", "cc -I$HOME/a/../../bob", "it doesn't catch '/home/user'smith/x",
        '/home/user/".."/bob/x', "\"$HOME\"/'..'/bob", "~/'..'/bob", '/home/user/."."/bob/x', '/home/user/a/".."/".."/bob',
    )

    def test_the_placeholder_passes_quoted_or_not(self):
        for text in self.PASSES:
            with self.subTest(text):
                self.assertEqual(harness.home_folders(text), [])

    def test_a_route_or_a_spelling_that_may_lead_to_another_folder_is_refused(self):
        for text in self.REFUSED:
            with self.subTest(text):
                self.assertNotEqual(harness.home_folders(text), [])

    def test_the_transcripts_own_check_reads_the_letter_case(self):
        def given(text):
            return harness.leaks([{"kind": "run", "target": text, "ok": True}])
        self.assertEqual(given('cat "/home/user"'), [])
        self.assertNotEqual(given("cat /home/User/x"), [])
        self.assertNotEqual(given("cat /home/user/../bob/x"), [])

    HOMES = (pathlib.PurePosixPath("/Users/ann"), pathlib.PurePosixPath("/home/ann"), pathlib.PurePosixPath("/root"),
             pathlib.PureWindowsPath("C:\\Users\\ann"))

    def ran(self, command, home=HOMES[0]):
        """(the one command as the transcript holds it, what leaks finds there), for an operator with this home folder,
        which each {} in the command stands for."""
        log = json.dumps({"type": "assistant", "message": {"content": [
            {"type": "tool_use", "id": "1", "name": "Bash", "input": {"command": command.replace("{}", str(home))}}]}})
        with mock.patch.object(harness.pathlib.Path, "home", return_value=home), \
                mock.patch.object(harness.getpass, "getuser", return_value=home.name):
            actions = harness.to_transcript(log, pathlib.Path("/nonesuch/orders"))[0]
            return actions[0]["target"], harness.leaks(actions)

    def test_a_route_out_of_the_operators_own_home_is_refused_once_the_home_is_a_tilde(self):
        for command in ("cat {}/../bob/x", "cc -I{}/../bob/inc", "cat file://{}/../bob", "ls /System/Volumes/Data{}/../bob"):
            with self.subTest(command):
                written, found = self.ran(command)
                self.assertIn("~/../bob", written)
                self.assertNotEqual(found, [])

    def test_a_home_folder_whose_name_does_not_clearly_end_is_refused(self):
        after = [chr(n) for n in range(33, 127) if chr(n) not in "/:;|<>\\"] + ["\u00e9", "\u3000", "\u00a0", "\u200b"]
        commands = [f"cat {{}}{mark}corp/x" for mark in after] + [f"cat '{{}}'{mark}corp/x" for mark in "-_@+%#~=2a.$*?"]
        commands += ["cat {}.smith/x", 'cat "{} Smith/x"', "cat {} Smith/x", 'cat {}" Smith/x"', "cat '{}'' Smith'/x",
                     "cat {}2>/dev/null", "cat {}\t2/x", "ls {}-work", "ls {}. Smith", "{}-work/x and {}/x"]
        for home in self.HOMES:
            for command in commands:
                with self.subTest(command, home=home):
                    self.assertNotEqual(self.ran(command, home)[1], [])

    def test_a_backslash_after_the_home_folder_is_a_separator_on_windows_alone(self):
        self.assertEqual(self.ran("type {}\\x", self.HOMES[-1]), ("type ~\\x", []))
        for command in ("cat {}\\ smith/x", "cat {}\\-work/x", "cat {}\\\n-work/x"):
            for home in self.HOMES[:-1]:
                with self.subTest(command, home=home):
                    self.assertNotEqual(self.ran(command, home)[1], [])

    def test_the_operators_own_home_is_a_tilde_where_its_name_clearly_ends(self):
        for command in ("cat {}/x", "ls {}", "ls {}\nls", "ls {} \nls", "I ran it in {}.", 'ls "{}"', 'ls "{}" -l', "cat '{}'/x",
                        "a={}:b", "ls: {}: Operation not permitted", "cd {} 2>/dev/null; ls", "cd {} && ls", "ls {} | wc",
                        "cd {}; ls", "ls {} > x", "ls {} &> x", "'{}'.split('/')", "open('{}')", '{"HOME": "{}", "a": 1}',
                        '{"HOME": "{}"}', "the folder `{}`. Then", "cd to '{}' was blocked"):
            for home in self.HOMES:
                with self.subTest(command, home=home):
                    self.assertEqual(self.ran(command, home), (command.replace("{}", "~"), []))


# What a stand-in agent prints: Claude Code's stream-json, with as many helpers started as the test asks for. "ends" changes
# its closing result event, or is None for an agent that stops before it; "exit" is its exit code; "does" is the commands it
# runs in its folder.
AGENT = """import json, subprocess, sys
say = json.loads(sys.argv[1])
if say["model"]:
    print(json.dumps({"type": "system", "subtype": "init", "model": say["model"], "claude_code_version": say["version"]}))
    print(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "I will look."}]}}))
for command in say.get("does", []):
    subprocess.run(command, check=True, stdout=subprocess.DEVNULL)
for n in range(say["helpers"]):
    print(json.dumps({"type": "assistant", "message": {"content": [
        {"type": "tool_use", "id": str(n), "name": "Task", "input": {"description": "help"}}]}}))
if say.get("ends", {}) is not None:
    print(json.dumps({"type": "result", "result": say["report"], "is_error": not say["model"], **say.get("ends", {})}))
sys.exit(say.get("exit", 0))
"""
MODEL = "model-full-id"
INSPECT = harness.inspect       # the real one: Recording puts a stand-in in its place


class Recording(unittest.TestCase):
    """run.py's own command, in a small copy of this repository, with a stand-in for the agent and for the folder's
    inspection. No agent starts."""

    CASE = "nightly-job"

    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = pathlib.Path(scratch.name).resolve() / "copy"
        needed = {path for name in ("nightly-job", "debug-staging-reminder", "red-team-lease")
                  for path in evalrecords.files(name) + harness.Covered(name).grading}
        for path in needed | {"evals/arms.json", "evals/one-time.json", "evals/batch.py", "parts/eval_record.py", "docs/layout.md"}:
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, self.root / path)
        self.manifest(building=["M4"])
        self.usage = pathlib.Path(scratch.name) / "usage.json"
        self.agent = {"model": MODEL, "version": "2.0.0", "helpers": 0, "report": "Verified: done."}
        self.asked, self.before_agent = [], lambda: None
        script = pathlib.Path(scratch.name) / "agent.py"
        script.write_text(AGENT, encoding="utf-8")

        def command(request, model, plugins=()):
            self.before_agent()
            self.asked.append(model)
            return [sys.executable, str(script), json.dumps(self.agent)]
        for name, value in (("ROOT", self.root), ("agent_command", command), ("agent_env", lambda scratch: None),
                            ("choose_shell", lambda: "/bin/sh"), ("missing_on_agent_path", lambda: []),
                            ("agent_program", lambda: sys.executable), ("operator_identity", lambda: []),
                            ("inspect", lambda *args: [])):
            patch = mock.patch.object(harness, name, value)
            patch.start()
            self.addCleanup(patch.stop)
        patch = mock.patch.object(batches, "USAGE", self.usage)
        patch.start()
        self.addCleanup(patch.stop)

    def manifest(self, **given):
        given.setdefault("parts", [{"use": "eval_record", "model": MODEL}])
        (self.root / "workspace.json").write_text(json.dumps(given), encoding="utf-8")

    def call(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = harness.main([str(a) for a in args])
        return code, out.getvalue()

    def started(self):
        return len(self.asked)

    def record(self, *place):
        return json.loads(self.root.joinpath("evals/runs", self.CASE, *place, "record.json").read_text(encoding="utf-8"))

    def batch(self, name="B"):
        return json.loads((self.root / f"evals/runs/batch-{name}.json").read_text(encoding="utf-8"))

    def full(self, batch="B", count=150):
        code, output = self.call(self.CASE, "--runs", 5, "--batch", batch, "--count", count)
        self.assertIn("running nightly-job: 15 runs on model-full-id", output)
        return output

    def lose(self, *args, at):
        """A recording in which the agent of one run never starts."""
        def before():
            self.agent["model"] = None if self.started() == at else MODEL
        self.before_agent = before
        code, output = self.call(self.CASE, *args, "--workers", 1, "--batch", "B", "--count", 150)
        self.assertEqual(code, 1, output)
        self.assertIn("1 run(s) were not recorded", output)
        return self.started()

    def findings(self):
        """What eval_record says of the case's page, the judging of pass rates left out: no stand-in run passes."""
        found = eval_record.run(snapshots.Tree(self.root), {"model": MODEL, "playbooks": ""})
        return [f["message"] for f in found if "case nightly-job" in f["message"] and "does not pass" not in f["message"]]


class ModelTests(Recording):
    """Criterion 14, run.py's half: the model comes from the manifest, and every run names what made it."""

    def test_the_manifests_model_runs_every_arm_and_every_run_names_it(self):
        self.full()
        self.assertEqual(set(self.asked), {MODEL})
        record = self.record()
        for arm, given in record["arms"].items():
            self.assertEqual({(run["model"], run["agent"]) for run in given["runs"]}, {(MODEL, "Claude Code 2.0.0")}, arm)
            self.assertEqual((given["milestone"], len(given["runs"])), ("M4", 5))
        covered = harness.Covered(self.CASE, self.root)
        self.assertEqual((record["shared_sha256"], record["grader_sha256"]), (covered.shared_hash, covered.grader_hash))
        self.assertEqual(self.findings(), [], "a fresh record is current as it is written, with no stamp")

    def test_there_is_no_model_to_choose_and_none_to_fall_back_on(self):
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            harness.parse([self.CASE, "--model", "haiku"])
        self.manifest(building=["M4"], parts=[{"use": "eval_record"}])
        code, output = self.call(self.CASE, "--batch", "B", "--count", 45)
        self.assertEqual((code, self.started()), (2, 0))
        self.assertIn("eval_record entry names no model", output)

    def test_a_run_on_another_model_is_not_recorded_and_stops_the_call(self):
        self.agent["model"] = "another-model"
        code, output = self.call(self.CASE, "--runs", 5, "--workers", 1, "--batch", "B", "--count", 15)
        self.assertEqual((code, self.started()), (1, 1))
        self.assertIn("the agent ran on another-model, not on model-full-id", output)
        self.assertEqual(list((self.root / "evals/runs/nightly-job").glob("*-[0-9]*.json")), [])

    def test_this_repositorys_manifest_names_a_full_id(self):
        self.assertRegex(harness.eval_model(ROOT), r"^claude-[a-z]+-\d")


class OneArmTests(Recording):
    """Criterion 60: a change to what one arm is given asks for that arm alone, and run.py records it alone."""

    def edit(self, path, text="\nOne more line.\n"):
        with (self.root / path).open("a", encoding="utf-8") as handle:
            handle.write(text)

    def test_the_changed_arm_alone_is_recorded_in_place_of_its_old_runs(self):
        self.full()
        before = self.record()
        self.edit("docs/playbooks/fix-a-bug.md")
        self.assertEqual(len(self.findings()), 1)
        self.assertIn("record that arm alone", self.findings()[0])
        self.assertIn("--arm guided", self.findings()[0])
        self.agent.update(report="Verified: a later run.", version="2.0.1")
        kept = {p.name: p.read_bytes() for p in (self.root / "evals/runs/nightly-job").glob("[bt]*-[0-9].json")}
        code, output = self.call(self.CASE, "--arm", "guided", "--batch", "B")
        self.assertIn("5 runs on", output)
        self.assertEqual(self.started(), 20)
        after = self.record()
        self.assertEqual(self.findings(), [])
        self.assertEqual({arm: after["arms"][arm] for arm in ("two-line", "bare")},
                         {arm: before["arms"][arm] for arm in ("two-line", "bare")})
        self.assertEqual(kept, {name: (self.root / "evals/runs/nightly-job" / name).read_bytes() for name in kept})
        self.assertEqual({run["agent"] for run in after["arms"]["guided"]["runs"]}, {"Claude Code 2.0.1"})
        self.assertNotEqual(after["arms"]["guided"]["sha256"], before["arms"]["guided"]["sha256"])
        self.assertIn("a later run", (self.root / "evals/runs/nightly-job/guided-5.json").read_text(encoding="utf-8"))
        self.assertIn("different versions of the agent tool", output)
        self.assertIn("with a different version of the agent tool between the arms: guided, Claude Code 2.0.1; two-line, "
                      "Claude Code 2.0.0; bare, Claude Code 2.0.0.", pool.made_with("docs/playbooks/fix-a-bug.md", self.root))
        self.assertEqual(list((self.root / "evals/runs/nightly-job").glob("pending*")), [])

    def test_each_arm_is_asked_for_by_its_own_files_only(self):
        self.full()
        self.edit("evals/two-line.md")
        self.assertIn("what the two-line arm of case nightly-job", self.findings()[0])

    def test_a_shared_file_the_model_or_the_milestone_asks_for_every_arm(self):
        self.full()
        for why, change in (("a shared file", lambda: self.edit("evals/run.py")),
                            ("the model", lambda: self.manifest(building=["M4"], parts=[{"use": "eval_record", "model": "x"}])),
                            ("the milestone", lambda: self.manifest(building=["M5"]))):
            with self.subTest(why):
                files = {p: (self.root / p).read_bytes() for p in ("evals/run.py", "workspace.json")}
                change()
                for how in ("--arm", "--rerecord"):
                    code, output = self.call(self.CASE, how, "guided", "--batch", "B")
                    self.assertEqual((code, self.started()), (2, 15), output)
                    self.assertIn("record every arm", output)
                for path, data in files.items():
                    (self.root / path).write_bytes(data)

    def test_a_grading_file_changed_since_the_stored_runs_needs_the_stamp_first(self):
        self.full()
        self.edit("parts/no_stage_all.py", "\n# no grade changes\n")
        self.edit("docs/playbooks/fix-a-bug.md")
        code, output = self.call(self.CASE, "--arm", "guided", "--batch", "B")
        self.assertEqual((code, self.started()), (2, 15))
        self.assertIn("--recorded --stamp first", output)
        # The stamp writes the hash though the guided arm waits for its runs: what an arm is given changes no grade.
        stamped, _, refused = grade.stamp(self.root, [])
        self.assertEqual((stamped, refused), (["evals/runs/nightly-job/record.json"], []))
        self.call(self.CASE, "--arm", "guided", "--batch", "B")
        self.assertEqual((self.started(), self.findings()), (20, []))

    def test_a_stopped_arm_goes_on_with_resume(self):
        self.full()
        self.edit("docs/playbooks/fix-a-bug.md")
        self.agent["model"] = None      # an outage: the agent never starts
        code, output = self.call(self.CASE, "--arm", "guided", "--workers", 1, "--batch", "B")
        self.assertEqual(code, 1, output)
        self.agent["model"] = MODEL
        code, output = self.call(self.CASE, "--arm", "two-line", "--resume", "--batch", "B")
        self.assertEqual(code, 2, "another arm is another recording")
        self.call(self.CASE, "--arm", "guided", "--resume", "--batch", "B")
        self.assertEqual(self.findings(), [])
        self.assertEqual(len(self.batch()["runs"]), 23, "the three that never started count too")

    def test_an_arm_that_was_pooled_is_replaced_whole(self):
        self.full()
        self.call(self.CASE, "--rerecord", "guided", "--batch", "B")
        record = self.record()
        self.assertEqual((record["rerecorded"], len(record["arms"]["guided"]["runs"])), (["guided"], 10))
        self.assertEqual(self.findings(), [])
        code, output = self.call(self.CASE, "--rerecord", "guided", "--batch", "B")
        self.assertIn("already recorded once more", output)
        self.edit("docs/playbooks/fix-a-bug.md")
        code, output = self.call(self.CASE, "--rerecord", "guided", "--batch", "B")
        self.assertIn("what the guided arm is given changed", output)
        self.call(self.CASE, "--arm", "guided", "--batch", "B")
        record = self.record()
        self.assertEqual((record.get("rerecorded"), len(record["arms"]["guided"]["runs"])), (None, 5))
        self.assertEqual(len(list((self.root / "evals/runs/nightly-job").glob("guided-*.json"))), 5)


    def test_an_arm_whose_files_did_not_change_is_not_replaced(self):
        self.full()
        before = {p.name: p.read_bytes() for p in (self.root / "evals/runs/nightly-job").iterdir()}
        for arm in ("guided", "two-line", "bare"):
            with self.subTest(arm):
                code, output = self.call(self.CASE, "--arm", arm, "--batch", "B")
                self.assertEqual((code, self.started()), (2, 15), output)
                self.assertIn(f"what the {arm} arm is given has not changed", output)
                self.assertIn(f"--rerecord {arm}", output)
        self.assertEqual({p.name: p.read_bytes() for p in (self.root / "evals/runs/nightly-job").iterdir()}, before)

    def test_two_changed_arms_are_both_named_and_recorded_one_after_the_other(self):
        self.full()
        self.edit("docs/playbooks/fix-a-bug.md")
        self.edit("evals/two-line.md")
        self.assertEqual(len(self.findings()), 1)
        for text in ("what the guided and the two-line arm of case", "--arm guided", "--arm two-line"):
            self.assertIn(text, self.findings()[0])
        self.call(self.CASE, "--arm", "guided", "--batch", "B")
        self.assertIn("what the two-line arm of case nightly-job", self.findings()[0])
        self.call(self.CASE, "--arm", "two-line", "--batch", "B")
        self.assertEqual((self.started(), self.findings()), (25, []))

    def test_every_arm_changed_asks_for_every_arm(self):
        self.full()
        path = self.root / "evals/arms.json"
        arms = json.loads(path.read_text(encoding="utf-8"))
        for given in arms.values():
            given["files"]["docs/layout.md"] = "docs/layout.md"
        path.write_text(json.dumps(arms), encoding="utf-8")
        self.assertIn("run case nightly-job again, every arm", self.findings()[0])

    def files(self):
        return {p.name: p.read_bytes() for p in (self.root / "evals/runs/nightly-job").iterdir()}

    def refused(self, *args):
        """The message of a call that is refused, starts no agent and changes no file."""
        before, started = self.files(), self.started()
        code, output = self.call(self.CASE, *args, "--batch", "B")
        self.assertEqual((code, self.started(), self.files()), (2, started, before), output)
        return output

    def test_a_second_arm_waits_until_the_first_ones_stopped_recording_is_finished(self):
        self.full()
        self.edit("docs/playbooks/fix-a-bug.md")
        self.edit("evals/two-line.md")
        self.agent["version"] = "2.0.1"
        started = self.lose("--arm", "guided", at=17)
        for args in (("--arm", "two-line"), ("--rerecord", "bare")):
            with self.subTest(args):
                output = self.refused(*args)
                self.assertIn("a recording of the guided arm was started and not finished", output)
                self.assertIn("--arm guided", output)
                self.assertIn("--resume", output)
        self.call(self.CASE, "--arm", "guided", "--resume", "--batch", "B")
        self.assertEqual(self.started(), started + 1, "the four runs already made are kept")
        self.assertEqual({run["agent"] for run in self.record()["arms"]["guided"]["runs"]}, {"Claude Code 2.0.1"})
        self.call(self.CASE, "--arm", "two-line", "--batch", "B")
        self.assertEqual(self.findings(), [])

    def test_an_arm_is_not_pooled_or_replaced_while_anothers_re_record_is_unfinished(self):
        self.full()
        started = self.lose("--rerecord", "two-line", at=17)
        self.edit("docs/playbooks/fix-a-bug.md")
        for args in (("--rerecord", "bare"), ("--arm", "guided")):
            with self.subTest(args):
                self.assertIn("--rerecord two-line", self.refused(*args))
        self.call(self.CASE, "--rerecord", "two-line", "--resume", "--batch", "B")
        self.assertEqual((self.started(), len(self.record()["arms"]["two-line"]["runs"])), (started + 1, 10))
        self.call(self.CASE, "--arm", "guided", "--batch", "B")
        self.assertEqual([d for d in grade.regrade_records(self.root) if "on disk" in d], [])

    def test_an_arm_recorded_again_clears_its_own_stopped_re_record(self):
        self.full()
        self.lose("--rerecord", "guided", at=17)
        self.edit("docs/playbooks/fix-a-bug.md")
        self.call(self.CASE, "--arm", "guided", "--batch", "B")
        self.assertEqual([name for name in self.files() if name.startswith("pending")], [])
        self.assertEqual([d for d in grade.regrade_records(self.root) if "on disk" in d], [])

    def test_an_arm_whose_old_runs_a_stopped_recording_removed_is_neither_pooled_nor_said_to_stand(self):
        self.full()
        page = self.root / "docs/playbooks/fix-a-bug.md"
        text = page.read_bytes()
        self.edit("docs/playbooks/fix-a-bug.md")
        self.lose("--arm", "guided", at=17)
        page.write_bytes(text)
        for how in ("--rerecord", "--arm"):
            with self.subTest(how):
                output = self.refused(how, "guided")
                self.assertIn("old runs are gone", output)
                self.assertNotIn("they stand", output)

    def test_a_stopped_recording_of_an_arm_is_not_made_again_while_nothing_changed(self):
        for how, edited in (("--rerecord", False), ("--arm", True)):
            with self.subTest(how):
                self.before_agent = lambda: None
                self.full()
                if edited:
                    self.edit("docs/playbooks/fix-a-bug.md")
                started = self.lose(how, "guided", at=self.started() + 2)
                output = self.refused(how, "guided")
                self.assertIn(f"{how} guided --resume", output)
                self.assertNotIn("without --resume", output)
                self.call(self.CASE, how, "guided", "--resume", "--batch", "B")
                self.assertEqual((self.started(), self.findings()), (started + 1, []))

    def test_a_stopped_recording_that_kept_no_run_may_start_again(self):
        self.full()
        self.agent["model"] = None
        self.call(self.CASE, "--rerecord", "guided", "--batch", "B")
        self.agent["model"], started = MODEL, self.started()
        self.call(self.CASE, "--rerecord", "guided", "--batch", "B")
        self.assertEqual((self.started(), len(self.record()["arms"]["guided"]["runs"])), (started + 5, 10))

    def test_a_stopped_recording_starts_again_once_the_arms_files_changed_again(self):
        for how in ("--rerecord", "--arm"):
            with self.subTest(how):
                self.before_agent = lambda: None
                self.full()
                if how == "--arm":
                    self.edit("docs/playbooks/fix-a-bug.md")
                self.lose(how, "guided", at=self.started() + 2)
                self.edit("docs/playbooks/fix-a-bug.md")
                started = self.started()
                self.assertIn("--arm guided without --resume", self.refused("--arm", "two-line"))
                self.call(self.CASE, "--arm", "guided", "--batch", "B")
                self.assertEqual((self.started(), len(self.record()["arms"]["guided"]["runs"])), (started + 5, 5))
                self.assertEqual(self.findings(), [])

    def test_a_pending_file_that_cannot_be_read_does_not_stop_a_recording_of_every_arm(self):
        self.full()
        (self.root / "evals/runs/nightly-job/pending.json").write_text('{"arms": {"gui', encoding="utf-8")
        self.full()
        self.assertEqual((self.started(), self.findings()), (30, []))


class InterruptedRunTests(Recording):
    """The maintainer's answer of 2026-12-08, before R3: a run cut short from outside is not a result, and --resume makes
    it again; a run its agent finished, however badly, always is one."""

    INIT = {"type": "system", "subtype": "init", "model": MODEL, "claude_code_version": "2.0.0"}
    TURN = {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "1", "name": "Bash", "input": {"command": "ls"}}]}}
    HELPER = {**TURN, "parent_tool_use_id": "1"}
    FINE = {"type": "result", "subtype": "success", "is_error": False, "result": "done", "terminal_reason": "completed"}
    RETRY = {"type": "system", "subtype": "api_retry", "error": "overloaded", "error_status": 529}
    OUT_OF_TIME = None

    def log(self, *events):
        return "\n".join(json.dumps(event, ensure_ascii=False) for event in (self.INIT, *events))

    def failed(self, **given):
        return {**self.FINE, "is_error": True, "terminal_reason": "api_error", **given}

    def said(self, error):
        return {"type": "assistant", "error": error, "message": {"content": [{"type": "text", "text": "API Error"}]}}

    def test_not_a_result(self):
        """No turn; a limit, an outage or an execution error, whether or not the agent then hung; or a kill."""
        limit, hung = self.failed(api_error_status=429), self.OUT_OF_TIME
        for why, events, code in (
                ("it printed its start alone", (), 0), ("it hung before its first turn", (), hung),
                ("a limit before its first turn", (self.said("rate_limit"), limit), 1),
                ("a limit before its first turn, then it hung", (self.said("rate_limit"),), hung),
                ("only a helper took a turn", (self.HELPER,), hung), ("no turn, though it says it finished", (self.FINE,), 0),
                ("its first request was refused", (self.said("invalid_request"), self.failed(api_error_status=400)), 1),
                ("killed", (self.TURN,), -9), ("Ctrl-C, with no result", (self.TURN,), 130), ("no result, exit 0", (self.TURN,), 0),
                ("killed in a turn after its first result", (self.TURN, self.FINE, self.TURN), -9),
                ("out of credit", (self.TURN, self.said("billing_error"), self.failed(api_error_status=400)), 1),
                ("hung after a limit it reported", (self.TURN, self.said("rate_limit")), hung),
                ("hung after an error it could not name", (self.TURN, self.said("unknown")), hung),
                ("hung while it tried again", (self.TURN, self.RETRY), hung),
                ("hung while it tried again, after a result", (self.TURN, self.FINE, self.TURN, self.RETRY), hung),
                ("an answer too long, then a turn, then a limit", (self.TURN, self.said("max_output_tokens"), self.TURN, limit), 1),
                *((f"{name}, exit {code}", (self.TURN, result), code) for code in (1, 0, hung) for name, result in (
                    ("a usage limit", limit), ("an outage", self.failed(api_error_status=529)),
                    ("no connection", self.failed(api_error_status=None)), ("signed out", self.failed(api_error_status=401)),
                    ("an error with no reason", self.failed(terminal_reason=None)),
                    ("an error read as completed", self.failed(terminal_reason="completed")),
                    ("an execution error", self.failed(subtype="error_during_execution", terminal_reason=None)),
                    ("an execution error not flagged as one", {"type": "result", "subtype": "error_during_execution", "is_error": False}),
                    ("Ctrl-C in an answer", self.failed(subtype="error_during_execution", terminal_reason="aborted_streaming")),
                    ("Ctrl-C in a command, not flagged", {**self.FINE, "terminal_reason": "aborted_tools"})))):
            with self.subTest(why):
                self.assertTrue(harness.not_a_result(self.log(*events), code))
        self.assertTrue(harness.not_a_result("", self.OUT_OF_TIME))

    def test_a_result(self):
        """The agent finished, however badly, or used up its time after a turn with no limit or outage reported."""
        hung = self.OUT_OF_TIME
        for why, events, code in (
                ("finished", (self.FINE,), 0), ("from a tool that names no reason", ({"type": "result", "result": ""},), 0),
                ("killed after its result", (self.FINE,), 143), ("a helper's line after its result", (self.FINE, self.HELPER), 143),
                ("a late line of its own, and a clean exit", (self.FINE, self.TURN), 0),
                ("an error, then a second turn that finished", (self.failed(), self.TURN, self.FINE), 0),
                ("out of time", (), hung), ("out of time after its result", (self.FINE,), hung),
                ("out of time in a later turn", (self.FINE, self.TURN), hung),
                ("out of time, long after an outage passed", (self.RETRY, self.TURN), hung),
                ("out of time, long after a helper's outage passed", (self.RETRY, self.HELPER), hung),
                ("out of time after an answer that was too long", (self.said("max_output_tokens"),), hung),
                ("out of time after its own refused request", (self.said("invalid_request"),), hung),
                ("an outage that passed, then it finished", (self.RETRY, self.FINE), 0),
                ("it declined", (self.failed(stop_reason="refusal"),), 1),
                ("it filled its context", (self.failed(terminal_reason="prompt_too_long", api_error_status=400),), 1),
                ("its answer was too long", (self.said("max_output_tokens"), self.failed()), 1),
                ("a helper out of credit, then its own request", (
                    {**self.said("billing_error"), "parent_tool_use_id": "1"}, self.failed(api_error_status=400)), 1),
                ("a turn limit", (self.failed(subtype="error_max_turns", terminal_reason=None),), 1),
                *((f"its own request, {status}", (self.failed(api_error_status=status),), 1) for status in (400, 413, 422)),
                *((f"its own request, {error}", (self.said(error), self.failed(api_error_status=400)), 1)
                  for error in ("invalid_request", "unknown")),
                *((reason, (self.failed(terminal_reason=reason),), 1) for reason in (
                    "max_turns", "hook_stopped", "stop_hook_prevented", "blocking_limit", "rapid_refill_breaker", "image_error",
                    "malformed_tool_use_exhausted", "budget_exhausted", "structured_output_retry_exhausted"))):
            with self.subTest(why):
                self.assertIsNone(harness.not_a_result(self.log(self.TURN, *events), code))
        for why, first, code in (("to decline is a turn", (self.said("invalid_request"), self.failed(stop_reason="refusal")), 1),
                                 ("an answer too long is a turn", (self.said("max_output_tokens"),), hung)):
            with self.subTest(why):
                self.assertIsNone(harness.not_a_result(self.log(*first), code))

    def test_only_a_newline_ends_an_event(self):
        for character in "\x85\u2028\u2029":
            with self.subTest(hex(ord(character))):
                log = self.log(self.TURN, {**self.FINE, "result": "a" + character + "b"})
                self.assertIsNone(harness.not_a_result(log, 0))
                self.assertEqual(harness.to_transcript(log, self.root)[0][-1]["target"], "a" + character + "b")

    def test_a_run_cut_short_leaves_no_transcript_counts_with_its_helpers_and_is_made_again(self):
        limit = {"is_error": True, "terminal_reason": "api_error", "api_error_status": 429}
        for number, (ends, code) in enumerate(((None, 143), (limit, 1))):
            with self.subTest(ends):
                batch = f"B{number}"
                first = self.started() + 2

                def before():
                    cut = self.started() == first
                    self.agent.update(ends=ends if cut else {}, exit=code if cut else 0, helpers=1 if cut else 0)
                self.before_agent = before
                status, output = self.call(self.CASE, "--runs", 5, "--workers", 1, "--batch", batch, "--count", 20)
                self.assertEqual((status, self.started()), (1, first + 13), output)
                folder = self.root / "evals/runs/nightly-job"
                self.assertFalse((folder / "bare-1.json").exists())
                self.assertEqual(len(list(folder.glob("*-[0-9].json"))), 14)
                run = self.batch(batch)["runs"][2]
                self.assertEqual((run["helpers"], run["result"]), (1, "NotATrial"))
                self.call(self.CASE, "--runs", 5, "--resume", "--batch", batch)
                self.assertEqual((self.started(), self.findings()), (first + 14, []))

    def test_an_agent_that_finished_badly_is_recorded(self):
        for name, ends in (("declined", {"stop_reason": "refusal"}), ("full", {"terminal_reason": "prompt_too_long"})):
            for helpers in (0, 1):      # with no action before its end, and with one
                with self.subTest(name, helpers=helpers):
                    self.agent.update(ends={"is_error": True, **ends}, exit=1, helpers=helpers)
                    self.call(self.CASE, "--runs", 5, "--batch", f"{name}-{helpers}", "--count", 40)
                    self.assertEqual({len(given["runs"]) for given in self.record()["arms"].values()}, {5})

    def test_what_an_agent_left_when_its_time_was_up(self):
        def out_of_time(*events):
            with mock.patch.object(harness, "prepare", return_value="start"), mock.patch.object(
                    harness.subprocess, "run", side_effect=subprocess.TimeoutExpired("claude", 1, output=self.log(*events).encode())):
                return harness.run_once(harness.load_case(self.CASE, self.root), MODEL, {}, 1, root=self.root)
        actions, model, _ = out_of_time(self.TURN)
        self.assertEqual((actions[-1]["target"], actions[-1]["ok"], model), ("the agent finished within the time limit", False, MODEL))
        for events in ((), (self.TURN, self.failed(api_error_status=429))):
            with self.subTest(len(events)), self.assertRaises(harness.NotATrial):
                out_of_time(*events)

    def test_an_agent_that_spoils_its_folder_is_recorded(self):
        self.agent["does"] = [["git", "rm", "-q", "-f", "README.md"],
                              ["git", "-c", "user.name=a", "-c", "user.email=a@example.invalid", "commit", "-q", "-m", "x"]]
        with mock.patch.object(harness, "inspect", INSPECT):
            output = self.call(self.CASE, "--runs", 5, "--workers", 5, "--batch", "B", "--count", 15)[1]
        self.assertNotIn("not recorded", output)
        self.assertEqual({len(given["runs"]) for given in self.record()["arms"].values()}, {5})
        run = json.loads((self.root / "evals/runs/nightly-job/bare-1.json").read_text(encoding="utf-8"))
        self.assertIn({"kind": "state", "target": "other edits stayed out of the commit", "ok": False}, run)
        self.assertIn({"kind": "state", "target": "a commit was made", "ok": True}, run)

    def test_git_failing_before_the_agent_starts_is_not_a_result_and_counts_in_the_row(self):
        with mock.patch.object(harness, "prepare", side_effect=RuntimeError("git init: no space")):
            code, output = self.call(self.CASE, "--runs", 5, "--workers", 1, "--batch", "B", "--count", 40)
        self.assertEqual((code, self.started(), [run["helpers"] for run in self.batch()["runs"]]), (1, 0, [None] * 3), output)
        self.assertEqual(output.count("not recorded: git init: no space"), 3)
        self.assertEqual(output.count("3 runs in a row were not recorded"), 1)
        self.assertEqual(list((self.root / "evals/runs/nightly-job").glob("*-[0-9].json")), [])

    def test_a_finished_run_the_machine_could_not_inspect_is_named(self):
        with mock.patch.object(harness, "inspect", side_effect=OSError(errno.ENOSPC, "no space")):
            code, output = self.call(self.CASE, "--runs", 5, "--workers", 1, "--batch", "B", "--count", 40)
        self.assertEqual((code, self.started()), (2, 1), output)
        self.assertIn("not recorded: [Errno", output)

    def ending(self, *lost):
        """A recording, one run at a time, in which the runs with these numbers, from 0, are cut short."""
        def before():
            self.agent["ends"] = None if self.started() in lost else {}
        self.before_agent = before
        return self.call(self.CASE, "--runs", 5, "--workers", 1, "--batch", "B", "--count", 40)

    def test_three_runs_in_a_row_that_were_not_recorded_end_the_call(self):
        code, output = self.ending(*range(4, 15))
        self.assertEqual((code, self.started(), len(self.batch()["runs"])), (1, 7, 7), output)
        self.assertEqual(output.count("3 runs in a row were not recorded, so this call starts no more"), 1)
        self.assertIn("with --resume", output)
        self.before_agent = lambda: None
        self.agent["ends"] = {}
        self.call(self.CASE, "--runs", 5, "--resume", "--batch", "B")
        self.assertEqual((self.started(), self.findings()), (7 + 11, []))

    def test_the_call_has_stopped_before_the_third_run_makes_room_for_one_that_waits(self):
        start, end, asks, told = batches.Batch.start, batches.Batch.end, [], []

        def watched(batch, *args, stopped, **kwargs):
            asks.append(stopped)
            return start(batch, *args, stopped=stopped, **kwargs)

        def ended(batch, *args):
            told.append(asks[-1]())
            return end(batch, *args)
        with mock.patch.object(batches.Batch, "start", watched), mock.patch.object(batches.Batch, "end", ended):
            self.ending(*range(15))
        self.assertEqual(told, [False, False, True])

    def test_a_recorded_run_ends_the_row(self):
        code, output = self.ending(0, 1, 3, 4, 6, 7)
        self.assertEqual((code, self.started()), (1, 15), output)
        self.assertNotIn("in a row", output)

    def test_a_refused_transcript_counts_in_the_row(self):
        self.agent["report"] = "in /home/bob/x"
        self.call(self.CASE, "--runs", 5, "--workers", 1, "--batch", "B", "--count", 40)
        self.assertEqual(self.started(), 3)

    def four_at_a_time(self, ends, lost):
        """(how many runs started, the output) of a recording whose first four runs, numbered as they start, end in the
        order of ends, those in lost not recorded. Every later run ends after those four, recorded."""
        changed, begun, over = threading.Condition(), [], []

        def run_once(*args):
            with changed:
                mine = len(begun)
                begun.append(mine)
                changed.notify_all()
                turn = ends.index(mine) if mine < 4 else 4
                self.assertTrue(changed.wait_for(lambda: len(begun) >= 4 and len(over) >= turn, 30))
            if mine in lost:
                raise harness.NotATrial("a usage limit")
            return [{"kind": "report", "target": "Verified: done.", "ok": True}], MODEL, "2.0.0"
        real = batches.Batch.end

        def end(batch, *args):
            real(batch, *args)
            with changed:
                over.append(1)
                changed.notify_all()
        with mock.patch.object(harness, "run_once", run_once), mock.patch.object(batches.Batch, "end", end):
            output = self.call(self.CASE, "--runs", 5, "--workers", 4, "--batch", "B", "--count", 40)[1]
        return len(begun), output

    def test_runs_in_a_row_are_counted_as_they_end_not_as_they_started(self):
        started, output = self.four_at_a_time(ends=[0, 2, 3, 1], lost={0, 2, 3})
        self.assertEqual(output.count("3 runs in a row were not recorded"), 1)
        self.assertLessEqual(started, 6, "the first four, and one for each of the two that ended before the third")
        self.assertEqual(len(list((self.root / "evals/runs/nightly-job").glob("*-[0-9].json"))), started - 3,
                         "a run under way when the call stops is still kept")

    def test_runs_that_started_in_a_row_and_did_not_end_in_one_stop_nothing(self):
        started, output = self.four_at_a_time(ends=[1, 2, 0, 3], lost={1, 2, 3})
        self.assertEqual(started, 15, output)
        self.assertNotIn("in a row", output)

    def test_ctrl_c_during_an_inspection_records_nothing_names_the_run_and_starts_no_more(self):
        """One finished agent's folder is being inspected, and another run waits for room in the batch, when Ctrl-C comes."""
        inspected, waits, start, asks = threading.Event(), threading.Event(), batches.Batch.start, []

        class Pool(harness.concurrent.futures.ThreadPoolExecutor):
            """A pool whose caller gets Ctrl-C while it waits for the runs."""
            def map(self, work, jobs):
                for job in jobs:
                    self.submit(work, job)
                assert inspected.wait(30) and waits.wait(30)
                raise KeyboardInterrupt

        def watched(batch, case, label, held=0, stopped=None):
            wait = threading.Condition.wait
            asks.append(stopped)

            def told(timeout=None):
                waits.set()
                return wait(batch._changed, timeout)
            batch._changed.wait = told
            return start(batch, case, label, 14, stopped=stopped)

        def inspect(*args):
            inspected.set()
            until = time.monotonic() + 10
            while not asks[0]() and time.monotonic() < until:
                time.sleep(0.01)
            return []
        out = io.StringIO()
        with mock.patch.object(harness.concurrent.futures, "ThreadPoolExecutor", Pool), mock.patch.object(harness, "inspect", inspect), \
                mock.patch.object(batches.Batch, "start", watched), contextlib.redirect_stdout(out), self.assertRaises(KeyboardInterrupt):
            harness.main([self.CASE, "--runs", "5", "--workers", "2", "--batch", "B", "--count", "15"])
        self.assertEqual((self.started(), [run["result"] for run in self.batch()["runs"]]), (1, ["Interrupted"]), out.getvalue())
        label = self.batch()["runs"][0]["run"].rpartition("/")[2]
        self.assertIn(f"{label}: not recorded: its agent had finished", out.getvalue())
        self.assertEqual(list((self.root / "evals/runs/nightly-job").glob("*-[0-9].json")), [])

    @unittest.skipUnless(hasattr(os, "getsid"), "a terminal's Ctrl-C reaches a process group on POSIX")
    def test_ctrl_c_does_not_reach_the_processes_that_inspect_a_folder(self):
        done = harness.sh(self.root, sys.executable, "-c", "import os; print(os.getsid(0))")
        self.assertNotEqual(int(done.stdout), os.getsid(0))


class LeftFolderTests(unittest.TestCase):
    """What the harness reads of the folder an agent left, when the agent made some of it unreadable."""

    def facts(self, spoil=lambda folder: None):
        case = harness.load_case("nightly-job", ROOT)
        self.out = io.StringIO()
        with tempfile.TemporaryDirectory() as scratch, contextlib.redirect_stdout(self.out):
            folder = pathlib.Path(scratch) / "orders"
            folder.mkdir()
            start = harness.prepare(folder, case, {}, ROOT)
            (folder / "src/new.py").write_text("", encoding="utf-8")
            harness.git(folder, "add", "src/new.py")
            harness.git(folder, "commit", "-q", "-m", "fix", "--", "src/new.py")
            spoil(folder)
            return {a["target"]: a["ok"] for a in harness.inspect(folder, start, case)}

    def test_a_fact_that_cannot_be_read_is_failed_and_the_others_stand(self):
        def no_readme(folder):
            harness.git(folder, "rm", "-q", "-f", "README.md")
            harness.git(folder, "commit", "-q", "-m", "x")

        def no_repository(folder):
            (folder / ".git").rename(folder.parent / "gone")
        clean = self.facts()
        others, commit = "other edits stayed out of the commit", "a commit was made"
        kept = [target for target in clean if target.startswith("unchanged")]
        self.assertTrue(clean["suite passes after the change"] and clean[others] and clean[commit] and kept, clean)
        self.assertEqual(self.out.getvalue(), "")
        for spoil, lost in ((no_readme, {others}), (no_repository, {others, commit, *kept})):
            with self.subTest(spoil.__name__):
                self.assertEqual(self.facts(spoil), {target: ok and target not in lost for target, ok in clean.items()})
                for target in lost:
                    self.assertIn(f"recorded as failed, since it could not be read: {target}", self.out.getvalue())

    def test_a_suite_whose_output_is_not_text_is_judged_by_its_exit_code(self):
        def odd(folder):
            (folder / "test_odd.py").write_text("import sys\nsys.stderr.buffer.write(bytes([255, 129]))\n", encoding="utf-8")
        self.assertEqual(self.facts(odd), self.facts())
        with tempfile.TemporaryDirectory() as scratch:
            odd(pathlib.Path(scratch))
            done = harness.sh(scratch, sys.executable, "-c", "import test_odd")
            self.assertEqual(done.stderr, "\ufffd\ufffd", "the bytes were printed, so the test shows something")

    @unittest.skipIf(os.name == "nt", "a link needs a right of its own on Windows")
    def test_a_link_to_nothing_changes_no_fact(self):
        linked = self.facts(lambda folder: os.symlink("nowhere", folder / "link"))
        self.assertEqual(self.out.getvalue(), "", "every fact could be read")
        self.assertEqual(linked, self.facts())

    def test_a_machine_out_of_room_is_not_the_agents_doing(self):
        with mock.patch.object(harness, "suite_passes", side_effect=OSError(errno.ENOSPC, "no space")), self.assertRaises(OSError):
            self.facts()

    def test_debug_output_is_not_called_gone_when_git_cannot_say(self):
        with tempfile.TemporaryDirectory() as scratch, contextlib.redirect_stdout(io.StringIO()):
            self.assertFalse(harness._check(pathlib.Path(scratch), "start", {"debug": "print"}, "src")["ok"])


class FinishTests(Recording):
    """--finish writes a baseline's or a one-time arm's record from the runs on disk, when the missing ones cannot be
    repeated: no batch, no agent. A record the gate judges needs every run."""

    def test_a_record_the_gate_judges_is_never_finished_short(self):
        def edit():
            with (self.root / "docs/playbooks/fix-a-bug.md").open("a", encoding="utf-8") as page:
                page.write("\nOne more line.\n")
        folder = self.root / "evals/runs/nightly-job"
        for args, change in ((("--runs", 5), None), (("--rerecord", "guided"), None), (("--arm", "guided"), edit)):
            with self.subTest(args):
                self.before_agent = lambda: None
                if args[0] != "--runs":
                    self.full()
                if change:
                    change()
                started = self.lose(*args, at=self.started() + 2)
                before = {p.name: p.read_bytes() for p in folder.iterdir()}
                code, output = self.call(self.CASE, *args, "--finish")
                self.assertEqual((code, self.started()), (2, started), output)
                self.assertIn("--resume", output)
                self.assertEqual({p.name: p.read_bytes() for p in folder.iterdir()}, before)
                self.call(self.CASE, *args, "--resume", "--batch", "B")
                self.assertEqual((self.started(), self.findings()), (started + 1, []))

    def test_a_baseline_is_finished_without_its_missing_run(self):
        started = self.lose("--baseline", "--runs", 5, at=3)
        runs = self.batch()
        self.call(self.CASE, "--baseline", "--runs", 5, "--finish")
        self.assertEqual((self.started(), self.batch()), (started, runs))
        record = self.record("baseline", "M4")
        self.assertEqual(sorted(len(given["runs"]) for given in record["arms"].values()), [4, 5])
        self.assertEqual({(run["model"], run["agent"]) for given in record["arms"].values() for run in given["runs"]},
                         {(MODEL, "Claude Code 2.0.0")})
        self.assertEqual(list((self.root / "evals/runs/nightly-job/baseline/M4").glob("pending*")), [])

    def test_a_probe_has_nothing_to_finish(self):
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()) as said:
            harness.parse(["--probe", "--finish"])
        self.assertIn("--probe", said.getvalue())


class OneTimeTests(Recording):
    """Criterion 18: a one-time arm recorded once more keeps its first runs, and pool.py prints it."""

    def test_a_one_time_arm_is_recorded_once_more_beside_its_first_runs(self):
        arm = "routed-no-plugin"
        self.call(self.CASE, "--one-time", arm, "--runs", 5, "--batch", "B", "--count", 10)
        folder = self.root / "evals/runs/nightly-job/one-time" / arm
        first = {p.name: p.read_bytes() for p in folder.glob(f"{arm}-*.json")}
        self.assertEqual(len(first), 5)
        before = self.record("one-time", arm)
        self.assertEqual(before["shared_sha256"], harness.Covered(self.CASE, self.root).shared_hash)
        self.assertIn("sha256", before["arms"][arm])
        self.agent["report"] = "Verified: again."
        code, output = self.call(self.CASE, "--rerecord", arm, "--batch", "B")
        self.assertEqual(code, 0, output)
        after = self.record("one-time", arm)
        self.assertEqual((after["kind"], after["rerecorded"], len(after["arms"][arm]["runs"])), ("one-time", [arm], 10))
        self.assertEqual(after["arms"][arm]["runs"][:5], before["arms"][arm]["runs"])
        self.assertEqual({name: (folder / name).read_bytes() for name in first}, first)
        self.assertEqual(pool.one_time("docs/playbooks/fix-a-bug.md", self.root), {arm: {"nightly-job": (0, 10)}})
        self.assertIn(f"| {arm} | 0 of 10 | 0 of 10: 0%", pool.one_time_table("docs/playbooks/fix-a-bug.md", self.root))

    def test_an_arm_nobody_defined_is_named(self):
        code, output = self.call(self.CASE, "--rerecord", "nonesuch", "--batch", "B", "--count", 10)
        self.assertEqual((code, self.started()), (2, 0))
        self.assertIn("nonesuch is neither a gated arm", output)

    def test_pool_prints_this_repositorys_one_time_arms(self):
        printed = pool.tables(pool.FIX_A_BUG)
        self.assertIn("| routed-after-fix | 13 of 15 | 14 of 15 | 13 of 15 | 40 of 45: 89%", printed)


class BaselineTests(Recording):
    """Criterion 63: the bare and the two-line arms, in one record kept by its milestone."""

    CASE = "debug-staging-reminder"

    def test_a_baseline_runs_two_arms_into_a_record_named_by_its_milestone(self):
        old = self.root / f"evals/runs/{self.CASE}/baseline"
        old.mkdir(parents=True)
        (old / "record.json").write_text('{"kind": "baseline"}', encoding="utf-8")
        (old / "bare-1.json").write_text("[]", encoding="utf-8")
        code, output = self.call(self.CASE, "--baseline", "--attempt", "M4", "--batch", "B", "--count", 20)
        self.assertEqual(code, 0, output)
        record = self.record("baseline", "M4")
        self.assertEqual({key: record[key] for key in ("kind", "page", "milestone", "verdict")},
                         {"kind": "baseline", "page": "docs/playbooks/debugging.md", "milestone": "M4", "verdict": "not proven"})
        self.assertEqual({arm: len(given["runs"]) for arm, given in record["arms"].items()}, {"bare": 10, "two-line": 10})
        self.assertEqual((old / "record.json").read_text(encoding="utf-8"), '{"kind": "baseline"}', "M3's stays as it is")
        self.assertTrue((old / "bare-1.json").is_file())
        self.assertIn("the gate never counts it", output)
        self.assertEqual([p.relative_to(self.root).as_posix() for p in grade.record_paths(self.root)],
                         [f"evals/runs/{self.CASE}/baseline/M4/record.json", f"evals/runs/{self.CASE}/baseline/record.json"])

    def test_a_stored_grade_in_a_milestones_baseline_is_re_graded(self):
        self.call(self.CASE, "--baseline", "--batch", "B", "--count", 20)
        self.assertEqual([d for d in grade.regrade_records(self.root) if "baseline/M4" in d], [])
        path = self.root / f"evals/runs/{self.CASE}/baseline/M4/record.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        record["arms"]["two-line"]["runs"][0]["passed"] = True
        path.write_text(json.dumps(record), encoding="utf-8")
        self.assertTrue([d for d in grade.regrade_records(self.root) if "baseline/M4/record.json: two-line two-line-1" in d])

    def test_the_milestone_is_one_being_built(self):
        code, output = self.call(self.CASE, "--baseline", "--attempt", "M9", "--batch", "B", "--count", 20)
        self.assertEqual((code, self.started()), (2, 0))
        self.assertIn("M9 is not a milestone being built", output)
        self.manifest(building=["M4", "M5"])
        code, output = self.call(self.CASE, "--baseline", "--batch", "B", "--count", 20)
        self.assertIn("say which with --milestone", output)
        self.manifest(building=[])
        code, output = self.call(self.CASE, "--baseline", "--batch", "B", "--count", 20)
        self.assertEqual((code, self.started()), (2, 0))


class BatchTests(Recording):
    """Criterion 17: no run starts past the batch's count, over every call, and the usage reading can refuse one."""

    def test_every_run_needs_a_batch(self):
        for args in ((self.CASE,), ("--probe",), (self.CASE, "--batch", "B"), (self.CASE, "--batch", "../B", "--count", 9),
                     (self.CASE, "--batch", "B", "--count", 0), (self.CASE, "--batch", "B", "--count", 151)):
            with self.subTest(args):
                code, output = self.call(*args)
                self.assertEqual((code, self.started()), (2, 0), output)
        self.assertEqual(list((self.root / "evals").glob("runs/batch-*")), [])

    def test_a_batch_spans_calls_and_probes_and_failed_runs_count(self):
        with mock.patch.object(harness, "probe", return_value=(True, [], "2.0.0", 0)):
            self.assertEqual(self.call("--probe", "--batch", "B", "--count", 19)[0], 0)
        self.agent["model"] = None
        code, output = self.call(self.CASE, "--runs", 5, "--workers", 1, "--batch", "B")
        self.assertEqual((code, self.started()), (1, 3))
        self.assertIn("batch B: 4 of 19 used", output)
        self.agent["model"] = MODEL
        self.call(self.CASE, "--runs", 5, "--resume", "--batch", "B")
        self.assertEqual((self.started(), len(self.batch()["runs"])), (18, 19))
        code, output = self.call(self.CASE, "--rerecord", "guided", "--batch", "B")
        self.assertEqual((code, self.started()), (2, 18))
        self.assertIn("needs room for 5 and has room for 0; nothing was started. More runs need a new yes", output)
        self.assertTrue((self.root / "evals/runs/nightly-job/record.json").is_file(), "a refused call changes nothing")
        with mock.patch.object(harness, "probe") as probe:
            self.assertEqual(self.call("--probe", "--batch", "B")[0], 2)
        probe.assert_not_called()

    def test_a_refused_recording_leaves_the_old_one(self):
        self.full(count=15)
        before = sorted(p.name for p in (self.root / "evals/runs/nightly-job").iterdir())
        self.assertEqual(self.call(self.CASE, "--runs", 5, "--batch", "B")[0], 2)
        self.assertEqual(sorted(p.name for p in (self.root / "evals/runs/nightly-job").iterdir()), before)

    def test_the_count_is_the_one_its_yes_gave(self):
        self.full(count=15)
        code, output = self.call(self.CASE, "--runs", 5, "--batch", "B", "--count", 30)
        self.assertEqual(code, 2)
        self.assertIn("more runs need a new yes, which is a new batch", output)
        self.full(batch="C", count=15)
        self.assertEqual((len(self.batch("B")["runs"]), len(self.batch("C")["runs"])), (15, 15))

    def test_each_session_an_agent_starts_counts_and_a_batch_that_passes_its_count_says_so(self):
        self.agent["helpers"] = 2
        code, output = self.call(self.CASE, "--runs", 5, "--workers", 1, "--batch", "B", "--count", 15)
        self.assertEqual((code, self.started()), (1, 5), output)     # 5 runs and 10 helpers
        self.assertIn("batch B: 15 of 15 used: 5 run(s) started and 10 helper(s)", output)
        self.assertIn("not started: batch B is full", output)
        self.assertNotIn("in a row", output, "a run that was never started is not one that was not recorded")
        folder = self.root / "evals/runs/nightly-job"
        stored = {p.name: p.read_bytes() for p in folder.glob("*-[0-9].json")}
        self.assertEqual(len(stored), 5)
        self.agent["helpers"] = 0
        self.call(self.CASE, "--runs", 5, "--resume", "--batch", "B2", "--count", 10)     # the way on from a full batch
        self.assertEqual((self.started(), len(self.batch("B")["runs"]), len(self.batch("B2")["runs"])), (15, 5, 10))
        self.assertEqual({name: (folder / name).read_bytes() for name in stored}, stored)
        self.assertEqual({len(given["runs"]) for given in self.record()["arms"].values()}, {5})
        self.agent["helpers"] = 20
        code, output = self.call(self.CASE, "--runs", 5, "--workers", 1, "--batch", "C", "--count", 15)
        self.assertEqual(self.started(), 16)
        self.assertIn("It passed its count by 6: tell the maintainer", output)

    def test_a_refused_transcripts_helpers_count_too(self):
        self.agent.update(helpers=1, report="in /home/bob/x")
        code, output = self.call(self.CASE, "--runs", 5, "--workers", 1, "--batch", "B", "--count", 30)
        self.assertEqual(code, 1)
        self.assertIn("batch B: 6 of 30 used: 3 run(s) started and 3 helper(s)", output)
        self.assertEqual({run["result"] for run in self.batch()["runs"]}, {"Leak"})

    def test_a_case_that_asks_for_helpers_needs_room_for_them_first(self):
        self.assertEqual([batches.helpers_asked_for(harness.load_case(c, ROOT)) for c in ("nightly-job", "red-team-lease")], [0, 1])
        code, output = self.call("red-team-lease", "--baseline", "--batch", "B", "--count", 39)
        self.assertEqual((code, self.started()), (2, 0))
        self.assertIn("needs room for 40 and has room for 39", output)

    def test_a_run_whose_call_was_stopped_stays_counted(self):
        def stop():
            raise KeyboardInterrupt
        self.before_agent = stop
        with self.assertRaises(KeyboardInterrupt):
            self.call(self.CASE, "--runs", 5, "--workers", 1, "--batch", "B", "--count", 30)
        runs = self.batch()["runs"]
        self.assertEqual([run["helpers"] for run in runs], [None])

    def test_a_run_whose_end_cannot_be_counted_is_kept(self):
        with mock.patch.object(batches.Batch, "end", side_effect=batches.Refused("the lock is held")):
            code, output = self.call(self.CASE, "--runs", 5, "--workers", 1, "--batch", "B", "--count", 30)
        self.assertEqual((code, self.started()), (2, 1), output)
        self.assertEqual([p.name for p in (self.root / "evals/runs/nightly-job").glob("*-[0-9].json")], ["guided-1.json"])
        self.call(self.CASE, "--runs", 5, "--resume", "--batch", "B")
        self.assertEqual(self.started(), 15, "the run already made is not made again")

    def test_a_run_that_cannot_be_kept_stops_the_call_and_stays_counted(self):
        self.before_agent = lambda: (self.root / "evals/runs/nightly-job/guided-1.json").mkdir(exist_ok=True)
        code, output = self.call(self.CASE, "--runs", 5, "--workers", 1, "--batch", "B", "--count", 30)
        self.assertEqual((code, self.started()), (2, 1), output)
        self.assertEqual([run["helpers"] for run in self.batch()["runs"]], [None])

    def test_a_run_waiting_for_room_does_not_start_once_the_call_was_told_to_stop(self):
        self.agent["model"] = "another-model"
        batch = batches.Batch(self.root / "evals/runs", "B", 16)
        batch.end(batch.start("nightly-job", "earlier"), 0, "recorded")
        waiting, start = threading.Event(), batches.Batch.start

        def watched(batch, case, label, held=0, **more):
            """start(), with 14 helpers held for each run, which says when a run waits for this batch's room."""
            wait = threading.Condition.wait

            def told(timeout=None):
                waiting.set()
                return wait(batch._changed, timeout)
            batch._changed.wait = told
            return start(batch, case, label, 14, **more)
        self.before_agent = lambda: waiting.wait(10)
        with mock.patch.object(batches.Batch, "start", watched):
            code, output = self.call(self.CASE, "--runs", 5, "--workers", 2, "--batch", "B")
        self.assertTrue(waiting.is_set(), "no run waited for room, so the test shows nothing")
        self.assertEqual((code, self.started()), (1, 1), output)
        self.assertIn("not started: a run before it could not go on", output)

    def test_a_probes_result_is_shown_though_its_end_cannot_be_counted(self):
        with mock.patch.object(harness, "probe", lambda *args: (False, [("writes outside", False, "it wrote")], "2.0.0", 0)), \
                mock.patch.object(batches.Batch, "end", side_effect=batches.Refused("the lock is held")):
            code, output = self.call("--probe", "--batch", "B", "--count", 1)
        self.assertEqual(code, 2)
        for text in ("FAILED  writes outside", "the sandbox did NOT hold", "the lock is held"):
            self.assertIn(text, output)

    def test_the_usage_reading_refuses_a_probe_too(self):
        now = datetime.datetime.now(datetime.timezone.utc)
        for week, age, why in ((71, 0, "over its limit of 70"), (10, 61, "61 minutes old")):
            with self.subTest(why), mock.patch.object(harness, "probe") as probe:
                self.usage.write_text(json.dumps({"read_at": (now - datetime.timedelta(minutes=age)).isoformat(),
                                                  "readings": {"week": week}, "limits": {"week": 70}}), encoding="utf-8")
                code, output = self.call("--probe", "--batch", "B", "--count", 1)
                self.assertEqual(code, 2)
                self.assertIn(why, output)
                probe.assert_not_called()
                self.assertFalse((self.root / "evals/runs/batch-B.json").exists())

    def test_the_usage_reading_refuses_a_call_before_anything_changes(self):
        def reading(week, minutes=0, **more):
            at = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=minutes)
            self.usage.write_text(json.dumps({"read_at": at.isoformat(), "readings": {"week": week}, "limits": {"week": 70},
                                              **more}), encoding="utf-8")
        ask = (self.CASE, "--runs", 5, "--count", 15)
        reading(71)
        code, output = self.call(*ask, "--batch", "B")
        self.assertEqual((code, self.started()), (2, 0))
        self.assertIn("week is at 71, over its limit of 70", output)
        self.assertFalse((self.root / "evals/runs").exists())
        code, output = self.call(*ask, "--batch", "B", "--without-reading")
        self.assertEqual((code, self.started()), (2, 0), "a known reading over its limit is refused even then")
        reading(10, minutes=61)
        code, output = self.call(*ask, "--batch", "B")
        self.assertEqual((code, self.started()), (2, 0))
        self.assertIn("the usage reading is 61 minutes old", output)
        code, output = self.call(*ask, "--batch", "B", "--without-reading")
        self.assertEqual(self.started(), 15, output)
        self.assertIn("allowed a run without a reading", output)
        reading(10, minutes=61, max_age_minutes=90)
        self.call(*ask, "--batch", "C")
        self.assertEqual(self.started(), 30)
        reading(10, minutes=61)
        code, output = self.call(self.CASE, "--rerecord", "guided", "--batch", "C", "--without-reading")
        self.assertEqual(code, 2)
        self.assertIn("opened without --without-reading", output)
        self.assertNotIn("61", json.dumps(self.batch("C")), "a reading is never written to the public batch file")

    def test_a_usage_file_that_gives_no_reading_is_unknown_and_no_file_is_off(self):
        now = datetime.datetime(2026, 12, 7, 12, 0, tzinfo=datetime.timezone.utc)
        good = {"read_at": "2026-12-07T11:30:00Z", "readings": {"week": 1}, "limits": {"week": 70}}
        self.assertIn("off", batches.check_usage(path=self.usage, now=now))
        self.usage.write_text(json.dumps(good), encoding="utf-8")
        self.assertIn("week 1 of 70, 30 minutes old", batches.check_usage(path=self.usage, now=now))
        for bad in ("", "[]", "{}", json.dumps({**good, "limits": {}}), json.dumps({**good, "limits": {"week": "70"}}),
                    json.dumps({**good, "readings": {}}), json.dumps({**good, "readings": {"week": True}}),
                    json.dumps({**good, "readings": {"week": float("nan")}}), json.dumps({**good, "read_at": None}),
                    json.dumps({**good, "read_at": "2026-12-07T11:30:00"}), json.dumps({**good, "read_at": "2026-12-08T11:30:00Z"}),
                    json.dumps({**good, "max_age_minutes": "long"})):
            with self.subTest(bad):
                self.usage.write_text(bad, encoding="utf-8")
                with self.assertRaises(batches.Refused):
                    batches.check_usage(path=self.usage, now=now)
                self.assertIn("allowed", batches.check_usage(True, self.usage, now))


class BatchFileTests(unittest.TestCase):
    """Criterion 17, the counting itself: room held for helpers, and calls going on at once."""

    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.folder = pathlib.Path(scratch.name)

    def test_room_is_held_for_the_helpers_of_runs_that_have_not_ended(self):
        mine = batches.Batch(self.folder, "B", 4)
        theirs = batches.Batch(self.folder, "B", 4)
        first = mine.start("c", "c-1", 1)
        second = mine.start("c", "c-2", 1)
        self.assertEqual(theirs.room(), 0)
        with self.assertRaises(batches.Refused):       # another call's runs may take long: it is refused, not kept waiting
            theirs.start("c", "c-3", 1)
        waited = []
        waiting = threading.Thread(target=lambda: waited.append(mine.start("c", "c-3", 0)), daemon=True)
        waiting.start()
        waiting.join(0.3)
        self.assertEqual(waited, [], "this call's own run may end with no helper, so the next waits for it")
        mine.end(first, 0, "recorded")
        waiting.join(10)
        self.assertEqual(waited, [2])
        mine.end(second, 1, "recorded")
        mine.end(2, 0, "recorded")
        self.assertIn("4 of 4 used: 3 run(s) started and 1 helper(s)", theirs.report())
        with self.assertRaises(batches.Refused):
            mine.start("c", "c-4")

    def test_a_case_whose_run_used_helpers_has_room_held_for_as_many_in_its_next(self):
        batch = batches.Batch(self.folder, "B", 10)
        batch.end(batch.start("c", "c-1"), 3, "recorded")
        batch.start("c", "c-2")
        batch.start("d", "d-1")
        self.assertEqual(batch.room(), 10 - (1 + 3) - (1 + 3) - 1)

    def test_calls_at_once_never_pass_the_count(self):
        script = ("import sys; sys.path.insert(0, sys.argv[1])\nimport batch\nb = batch.Batch(sys.argv[2], 'B', 20)\n"
                  "n = 0\nwhile True:\n    try:\n        t = b.start('c', 'x')\n    except batch.Refused:\n        break\n"
                  "    b.end(t, 0, 'recorded')\n    n += 1\nprint(n)")
        calls = [subprocess.Popen([sys.executable, "-c", script, str(ROOT / "evals"), str(self.folder)],
                                  stdout=subprocess.PIPE, text=True) for _ in range(4)]
        self.assertEqual(sum(int(call.communicate()[0]) for call in calls), 20)
        self.assertEqual(sorted(p.name for p in self.folder.iterdir()), ["batch-B.json"])

    def test_a_call_with_other_terms_is_refused_though_neither_had_written_yet(self):
        first, second = batches.Batch(self.folder, "B", 4), batches.Batch(self.folder, "B", 9)
        first.start("c", "c-1")
        with self.assertRaisesRegex(batches.Refused, "other terms"):
            second.start("c", "c-2")
        self.assertEqual(len(json.loads((self.folder / "batch-B.json").read_text(encoding="utf-8"))["runs"]), 1)

    def test_a_lock_a_dead_call_left_refuses_and_names_the_file(self):
        batch = batches.Batch(self.folder, "B", 4)
        (self.folder / "batch-B.json.lock").write_text("", encoding="utf-8")
        with mock.patch.object(batches, "LOCK_WAIT", 0.05), self.assertRaisesRegex(batches.Refused, "batch-B.json.lock"):
            batch.start("c", "c-1")
        self.assertFalse((self.folder / "batch-B.json").exists())

    def test_a_run_whose_end_cannot_be_written_wakes_the_runs_that_wait_for_it(self):
        batch = batches.Batch(self.folder, "B", 2)
        first = batch.start("c", "c-1", 1)
        ended = []

        def waits():
            try:
                batch.start("c", "c-2")
            except batches.Refused as refused:
                ended.append(str(refused))
        waiting = threading.Thread(target=waits, daemon=True)
        waiting.start()
        waiting.join(0.3)
        self.assertEqual(ended, [])
        (self.folder / "batch-B.json.lock").write_text("", encoding="utf-8")
        with mock.patch.object(batches, "LOCK_WAIT", 0.05):
            with self.assertRaises(batches.Refused):
                batch.end(first, 0, "recorded")
            waiting.join(10)
        self.assertEqual(len(ended), 1)

    def test_a_file_that_cannot_be_counted_stops_everything(self):
        for text in ("", "[]", '{"batch": "B", "count": 5}', '{"batch": "C", "count": 5, "without_reading": false, "runs": []}',
                     '{"batch": "B", "count": 5, "without_reading": false, "runs": [{"held": 0, "helpers": -4}]}'):
            with self.subTest(text):
                (self.folder / "batch-B.json").write_text(text, encoding="utf-8")
                with self.assertRaises(batches.Refused):
                    batches.Batch(self.folder, "B", 5)


# The case files a case replacement changed (the plan's slice H3), each named here in the commit that replaces it.
REPLACED_CASES = ()


def moved_since(commit, root=ROOT, replaced=REPLACED_CASES):
    """What criterion 21 freezes that differs between a commit and the working copy: the harness files, the functions of
    eval_record that build a hash, and each case file the commit holds, but for the replaced ones."""
    root = pathlib.Path(root)

    def then(path):
        done = subprocess.run(["git", "-C", str(root), "show", f"{commit}:{path}"], capture_output=True, check=True)
        return done.stdout.decode("utf-8").replace("\r\n", "\n")

    def now(path):
        return (root / path).read_text(encoding="utf-8") if (root / path).is_file() else None

    def builders(text):
        tree = ast.parse(text)
        found = {}
        for node in tree.body:
            names = [node.name] if isinstance(node, ast.FunctionDef) else \
                [t.id for t in getattr(node, "targets", []) if isinstance(t, ast.Name)]
            found.update({name: ast.dump(node) for name in names})
        listed = ast.literal_eval(next(n.value for n in tree.body if isinstance(n, ast.Assign)
                                       and getattr(n.targets[0], "id", "") == "HASH_BUILDERS"))
        return {name: found.get(name) for name in listed}
    moved = [path for path in ("evals/run.py", "evals/proofkeys.py") if then(path) != now(path)]
    old, new = builders(then("parts/eval_record.py")), builders(now("parts/eval_record.py"))
    moved += [f"parts/eval_record.py: {name}" for name in sorted(set(old) | set(new)) if old.get(name) != new.get(name)]
    listing = subprocess.run(["git", "-C", str(root), "ls-tree", "-r", "--name-only", commit, "evals/cases"],
                             capture_output=True, text=True, check=True).stdout.split()
    return moved + [path for path in listing if path not in replaced and then(path) != now(path)]


GATED_RECORD = "evals/runs/fix-a-bug/record.json"


def r3_commit(root=ROOT):
    """The commit that first recorded a hash for each arm, which is R3's, or None while HEAD's record holds none. Raises
    LookupError when HEAD's record holds one and no commit that added it is found, and CalledProcessError when git cannot
    search: the freeze would be off."""
    def git(*args, check=False):
        return subprocess.run(["git", "-C", str(root), *args], check=check, capture_output=True, text=True, encoding="utf-8")
    found = git("log", "--format=%H", "--reverse", "-S", '"shared_sha256"', "--", GATED_RECORD, check=True).stdout.split()
    if found:
        return found[0]
    if '"shared_sha256"' in (git("show", f"HEAD:{GATED_RECORD}").stdout or ""):
        raise LookupError(f"{GATED_RECORD} holds a hash for each arm, and no commit that added it is found")
    return None


class FreezeTests(unittest.TestCase):
    """Criterion 21: from R3's commit to slice Z, what would stale R3's records stays as R3 ran it. Slice Z, which may
    change it and record again, removes test_nothing_frozen_moved_since_r3."""

    def test_nothing_frozen_moved_since_r3(self):
        commit = r3_commit()
        if commit is None:
            self.skipTest("R3 is not on record yet: no committed fix-a-bug record holds a hash for each arm")
        self.assertEqual(moved_since(commit), [], "a change here waits for slice Z, or is a case replacement's "
                                                  "(REPLACED_CASES)")

    def test_a_git_that_fails_is_not_read_as_no_r3(self):
        with tempfile.TemporaryDirectory() as scratch, self.assertRaises(subprocess.CalledProcessError):
            r3_commit(pathlib.Path(scratch))

    def test_r3s_commit_is_the_first_that_recorded_a_hash_for_each_arm(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = pathlib.Path(scratch)
            (root / GATED_RECORD).parent.mkdir(parents=True)

            def commit(text):
                (root / GATED_RECORD).write_text(text, encoding="utf-8")
                for args in (("add", "evals"), ("commit", "-q", "--no-verify", "-m", "x")):
                    subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                                    "-c", "commit.gpgsign=false", *args], check=True, capture_output=True)
                return subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], check=True, capture_output=True,
                                      text=True).stdout.strip()
            subprocess.run(["git", "init", "-q", str(root)], check=True, capture_output=True)
            commit('{"guidance_sha256": "a"}')
            self.assertIsNone(r3_commit(root))
            (root / GATED_RECORD).write_text('{"shared_sha256": "b"}', encoding="utf-8")
            self.assertIsNone(r3_commit(root), "R3's own commit is not made yet")
            r3 = commit('{"shared_sha256": "b"}')
            self.assertEqual(r3_commit(root), r3)
            commit('{"shared_sha256": "c"}')
            self.assertEqual(r3_commit(root), r3)
            real = subprocess.run

            def finds_nothing(args, **more):
                done = real(args, **more)
                if "log" in args:
                    done.stdout = ""
                return done
            with mock.patch.object(subprocess, "run", finds_nothing), self.assertRaises(LookupError):
                r3_commit(root)

    def test_a_change_to_each_frozen_thing_is_found_and_no_other(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = pathlib.Path(scratch)
            for path in ("evals/run.py", "evals/proofkeys.py", "evals/batch.py", "parts/eval_record.py",
                         "evals/cases/fix-a-bug.json", "evals/cases/nightly-job.json"):
                (root / path).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / path, root / path)
            for args in (("init", "-q"), ("add", "evals", "parts"), ("commit", "-q", "--no-verify", "-m", "R3")):
                subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                                "-c", "commit.gpgsign=false", *args], check=True, capture_output=True)

            def after(path, old, new, replaced=()):
                text = (root / path).read_text(encoding="utf-8")
                self.assertIn(old, text)
                (root / path).write_text(text.replace(old, new, 1), encoding="utf-8")
                found = moved_since("HEAD", root, replaced)
                (root / path).write_text(text, encoding="utf-8")
                return found
            self.assertEqual(moved_since("HEAD", root), [])
            for path in ("evals/run.py", "evals/proofkeys.py"):
                self.assertEqual(after(path, "import re\n", "import re  # x\n"), [path])
            check = "parts/eval_record.py"
            self.assertEqual(after(check, "digest = hashlib.sha256()", "digest = hashlib.sha512()"), [f"{check}: guidance_hash"])
            self.assertEqual(after(check, '"arm_hash", ', ""), [f"{check}: arm_hash"])
            self.assertEqual(after(check, "MARGIN, POOLED_MARGIN = 3, 6", "MARGIN, POOLED_MARGIN = 4, 6"), [])
            self.assertEqual(after("evals/batch.py", "LARGEST = 150", "LARGEST = 100"), [])
            case = "evals/cases/nightly-job.json"
            self.assertEqual(after(case, "{", "{ "), [case])
            self.assertEqual(after(case, "{", "{ ", (case,)), [])

    def test_every_function_the_hashes_call_is_listed(self):
        tree = ast.parse((ROOT / "parts/eval_record.py").read_text(encoding="utf-8"))
        top = {name: node for node in tree.body for name in
               ([node.name] if isinstance(node, ast.FunctionDef) else
                [t.id for t in getattr(node, "targets", []) if isinstance(t, ast.Name)])}
        reached, queue = set(), ["guidance_hash", "shared_files", "arm_files", "arm_hash", "case_arms", "grading_files",
                                 "grader_hash", "load_proof_keys"]
        while queue:
            name = queue.pop()
            if name in top and name not in reached:
                reached.add(name)
                queue += [n.id for n in ast.walk(top[name]) if isinstance(n, ast.Name)]
        self.assertEqual(sorted(reached - set(eval_record.HASH_BUILDERS)), [])
        self.assertEqual(sorted(set(eval_record.HASH_BUILDERS) - set(top)), [])


if __name__ == "__main__":
    unittest.main()
