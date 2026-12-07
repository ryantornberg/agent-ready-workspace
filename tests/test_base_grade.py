"""CI's base-commit judge of a grade.py change, wslib/base_grade.py (Q117; findings 1, 4, 5 and 9 of m4/l3-ci's
review at b9b59f6, and rows 11, 15, 21, 22, 25 and 27 at aac3bb2).

The base commit's grade.py judges only the runs the base holds, by path and content; a run recorded since then is
left to the tree's own grade.py. It runs the base's text once, never the checkout's, and it starts from the base's
engine with no folder of the pull request on the import path. Run in a copy of this repository's evals/, parts/
and wslib/, committed as its own base.

Run: python3 -m unittest discover -b tests
"""
import contextlib
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import types
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from wslib import base_grade  # noqa: E402

NIGHTLY = "evals/runs/nightly-job"
NEW_RULE = ('    found = [(g["id"], grade_one(g, actions, root)) for g in case["graders"]]\n'
            '    if case.get("name") == "nightly-job":    # a new rule: every nightly-job report counts as marked\n'
            '        found = [(i, True if i == "report-marks-a-claim-verified" else ok) for i, ok in found]\n'
            '    return found\n')
OLD_RULE = '    return [(g["id"], grade_one(g, actions, root)) for g in case["graders"]]\n'


class BaseGradeTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.scratch = pathlib.Path(cls._tmp.name).resolve()
        cls.root = cls.scratch / "copy"
        listed = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z", "--", "evals", "parts", "wslib", "ws.py"],
                                capture_output=True, check=True).stdout.decode("utf-8").split("\0")
        for name in listed:
            if name and (ROOT / name).is_file():
                (cls.root / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, cls.root / name)
        # The base commit's engine, unpacked outside the tree as CI unpacks it.
        cls.engine = cls.scratch / "base-engine"
        shutil.copytree(ROOT / "wslib", cls.engine / "wslib", ignore=shutil.ignore_patterns("__pycache__"))
        cls.git("init", "-q")
        cls.git("add", "-A")
        cls.git("commit", "-q", "--no-verify", "-m", "base")
        cls.base = cls.git("rev-parse", "HEAD").stdout.strip()

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    @classmethod
    def git(cls, *args):
        return subprocess.run(["git", "-C", str(cls.root), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                               "-c", "commit.gpgsign=false", *args], check=True, capture_output=True, text=True)

    def setUp(self):
        self.addCleanup(self.git, "reset", "-q", "--hard", self.base)
        self.addCleanup(self.git, "clean", "-q", "-fd", "--", "evals")

    def edit(self, path, old, new):
        target = self.root / path
        text = target.read_text(encoding="utf-8")
        self.assertIn(old, text)
        target.write_text(text.replace(old, new, 1), encoding="utf-8")

    def judge(self, base=None):
        """The driver as CI starts it: the base engine's start.py, the script by its path outside the tree."""
        done = subprocess.run([sys.executable, str(self.engine / "wslib" / "start.py"), str(self.engine),
                               str(self.engine / "wslib" / "base_grade.py"), str(self.root), base or self.base],
                              capture_output=True, text=True, cwd=self.root,
                              env={k: v for k, v in os.environ.items() if not k.startswith("GITHUB_")})
        return done.returncode, done.stdout + done.stderr

    def before_this_change(self):
        """The step as b9b59f6 ran it: the base's text written into evals/ and started through the tree's launcher."""
        copy = self.root / "evals" / "grade_at_base.py"
        copy.write_bytes(self.git("show", f"{self.base}:evals/grade.py").stdout.encode("utf-8"))
        done = subprocess.run([sys.executable, str(self.root / "wslib" / "start.py"), str(self.root),
                               "evals/grade_at_base.py", "--recorded", "--base", self.base],
                              capture_output=True, text=True, cwd=self.root,
                              env={k: v for k, v in os.environ.items() if not k.startswith("GITHUB_")})
        copy.unlink()
        return done.returncode, done.stdout + done.stderr

    def record_again(self, folder, graded):
        """Record every record under folder again as run.py would: new transcripts, graded by the module given."""
        case = json.loads((self.root / f"evals/cases/{pathlib.PurePath(folder).name}.json").read_text(encoding="utf-8"))
        for path in sorted((self.root / folder).rglob("record.json")):
            record = json.loads(path.read_text(encoding="utf-8"))
            for given in record["arms"].values():
                for run in given["runs"]:
                    transcript = path.parent / run["transcript"]
                    actions = json.loads(transcript.read_text(encoding="utf-8"))
                    actions.append({"kind": "read", "target": "README.md", "ok": True})     # another run's content
                    transcript.write_text(json.dumps(actions, indent=2) + "\n", encoding="utf-8")
                    run["graders"] = dict(graded.grade(case, actions, self.root))
                    run["passed"] = all(run["graders"].values())
                given["runs_passing_each_grader"] = {g: sum(r["graders"][g] for r in given["runs"])
                                                     for g in given["runs_passing_each_grader"]}
                given["runs_passing_every_grader"] = sum(r["passed"] for r in given["runs"])
            path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")

    def tree_grade_py(self):
        graded = types.ModuleType("graded_by_the_change")
        graded.__file__ = str(self.root / "evals/grade.py")
        exec(compile((self.root / "evals/grade.py").read_text(encoding="utf-8"), "grade.py", "exec"), graded.__dict__)
        return graded

    def test_the_base_holds_the_same_runs_and_finds_no_difference(self):
        code, output = self.judge()
        self.assertEqual(code, 0, output)
        self.assertIn(f"no difference(s); the base commit's grade.py ({self.base[:12]}) judged the runs the base holds",
                      output)

    def test_a_grade_py_change_whose_cases_were_recorded_again_leaves_the_new_runs_to_the_tree_s_copy(self):
        """Findings 1 and 4: the new rule grades the re-recorded runs, which the base's copy never graded."""
        self.edit("evals/grade.py", OLD_RULE, NEW_RULE)
        self.record_again(NIGHTLY, self.tree_grade_py())
        code, output = self.judge()
        self.assertEqual(code, 0, output)
        self.assertIn("were left to this tree's grade.py, which the base's copy never graded", output)
        with self.subTest("the step before this change failed it: the base's copy re-graded every run"):
            code, output = self.before_this_change()
            self.assertEqual(code, 1, output)
            self.assertIn("report-marks-a-claim-verified is recorded as True and grades as False", output)

    def test_a_grade_the_tree_rewrote_on_a_run_the_base_holds_fails_whatever_the_tree_s_grade_py_says(self):
        """Finding 5 and Q117: the base's text judges, once; the checkout's grade.py, which here certifies anything,
        is never run."""
        self.edit("evals/grade.py", '    differences = []\n    runs = root / "evals" / "runs"\n', '    return []\n')
        path = self.root / NIGHTLY / "record.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        run = record["arms"]["guided"]["runs"][0]
        grader = sorted(run["graders"])[0]
        run["graders"][grader] = not run["graders"][grader]
        path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        code, output = self.judge()
        self.assertEqual(code, 1, output)
        self.assertIn(f"by the base commit's grade.py ({self.base[:12]}): {NIGHTLY}/record.json: guided "
                      f"{run['transcript']}: {grader} is recorded as", output)
        self.assertEqual(output.count("re-graded the stored transcripts"), 1, output)

    def test_a_base_whose_grade_py_cannot_be_read_or_cannot_re_grade_fails_closed(self):
        broken = (self.root / "evals/grade.py").read_text(encoding="utf-8").replace(
            "def regrade_records(root=ROOT):\n", "def regrade_records(root=ROOT):\n    raise ValueError('broken')\n", 1)
        for text, expected in ((broken, "it cannot re-grade: ValueError: broken"),
                               (None, "git cannot read evals/grade.py at the base commit")):
            with self.subTest(expected):
                if text is None:
                    self.git("rm", "-q", "evals/grade.py")
                else:
                    (self.root / "evals/grade.py").write_text(text, encoding="utf-8")
                    self.git("add", "evals/grade.py")
                self.git("commit", "-q", "--no-verify", "-m", "another base")
                code, output = self.judge(self.git("rev-parse", "HEAD").stdout.strip())
                self.assertEqual(code, 1, output)
                self.assertIn(expected, output)
                self.git("reset", "-q", "--hard", self.base)
        code, output = self.judge("no-such-ref")
        self.assertEqual(code, 2, output)

    def test_no_module_of_the_pull_request_s_evals_folder_stands_in_for_the_standard_library(self):
        """Finding 9: grade.py imports json and re; started from evals/, a json.py there would be the one loaded."""
        marker = self.scratch / "shadowed"
        self.addCleanup(lambda: marker.unlink() if marker.exists() else None)
        for name in ("json", "re", "types", "subprocess"):
            (self.root / "evals" / f"{name}.py").write_text(
                f"open({str(marker)!r}, 'a').write({name!r})\nraise SystemExit('shadowed')\n", encoding="utf-8")
        code, output = self.judge()
        self.assertFalse(marker.exists(), output)
        self.assertEqual(code, 0, output)
        with self.subTest("started as b9b59f6 started it, the pull request's json.py is loaded"):
            self.before_this_change()
            self.assertTrue(marker.exists())

    def test_which_lines_stand(self):
        records = {"evals/runs/x/record.json"}
        new = {"evals/runs/x/guided-16.json", "evals/runs/y/guided-16.json"}
        arms = {("evals/runs/x/record.json", "guided")}
        line = "evals/runs/{}/record.json: {}"
        for text, stands in ((line.format("x", "guided guided-1.json: g is recorded as True and grades as False"), True),
                             (line.format("x", "guided guided-16.json: g is recorded as True and grades as False"), False),
                             (line.format("x", "guided guided-16.json: cannot be graded: unknown type"), False),
                             (line.format("x", "guided: the counts per grader differ from the runs"), False),
                             (line.format("x", "bare: the counts per grader differ from the runs"), True),
                             (line.format("x", "the transcripts on disk are not the ones the record lists"), True),
                             (line.format("x", "cannot be read with its case: No such file: 'a.json'"), True),
                             (line.format("y", "guided guided-1.json: g is recorded as True and grades as False"), True),
                             (line.format("y", "guided guided-16.json: g is recorded as True and grades as False"), False),
                             (line.format("y", "cannot be read with its case: bad"), False),
                             ("no eval record found under evals/runs", True)):
            with self.subTest(text):
                self.assertEqual(base_grade.judged(text, records, new, arms), stands)

    def test_a_run_is_new_by_content_and_an_untracked_one_counts(self):
        folder = self.root / NIGHTLY
        layout = folder / "bare-1.json"
        layout.write_text(json.dumps(json.loads(layout.read_text(encoding="utf-8")), indent=1) + "\n", encoding="utf-8")
        content = folder / "bare-2.json"
        actions = json.loads(content.read_text(encoding="utf-8")) + [{"kind": "read", "target": "x", "ok": True}]
        content.write_text(json.dumps(actions, indent=2) + "\n", encoding="utf-8")
        (folder / "bare-16.json").write_text("[]\n", encoding="utf-8")
        (folder / "bare-17.json").write_bytes((folder / "bare-3.json").read_bytes())   # an old run under a new name
        records, new = base_grade.held(self.root, self.base)
        self.assertEqual(new, {f"{NIGHTLY}/bare-2.json", f"{NIGHTLY}/bare-16.json"})
        self.assertIn(f"{NIGHTLY}/record.json", records)

    def flip(self, record_path, transcript=None):
        """Flip the first grade of the guided arm's first run, after renaming its transcript when given a name."""
        record = json.loads(record_path.read_text(encoding="utf-8"))
        run = record["arms"]["guided"]["runs"][0]
        if transcript:
            (record_path.parent / run["transcript"]).rename(record_path.parent / transcript)
            run["transcript"] = transcript
        grader = sorted(run["graders"])[0]
        run["graders"][grader] = not run["graders"][grader]
        record_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        return run["transcript"], grader

    def test_a_run_the_base_holds_is_judged_under_a_new_name_or_in_a_moved_folder(self):
        """Row 21: an old run copied to a new name, or its record's folder moved, stays the base's to judge."""
        self.edit("evals/grade.py", '    differences = []\n    runs = root / "evals" / "runs"\n', '    return []\n')
        transcript, grader = self.flip(self.root / NIGHTLY / "record.json", "guided-99.json")
        code, output = self.judge()
        self.assertEqual(code, 1, output)
        self.assertIn(f"{NIGHTLY}/record.json: guided {transcript}: {grader} is recorded as", output)
        self.git("checkout", "-q", "--", ".")
        self.git("clean", "-q", "-fd", "--", "evals")
        moved = self.root / "evals/runs/nightly-job-moved"
        (self.root / NIGHTLY).rename(moved)
        transcript, grader = self.flip(moved / "record.json")
        code, output = self.judge()
        self.assertEqual(code, 1, output)
        self.assertIn(f"evals/runs/nightly-job-moved/record.json: guided {transcript}: {grader} is recorded as", output)

    def test_an_arm_or_transcript_name_that_is_not_one_word_is_refused(self):
        """Row 22: an arm named "guided new.json: x" would make a line on an old run read as one on new.json."""
        path = self.root / NIGHTLY / "record.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        record["arms"]["guided new.json: x"] = record["arms"].pop("guided")
        path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        code, output = self.judge()
        self.assertEqual(code, 1, output)
        self.assertIn("'guided new.json: x' is not one word", output)

    def test_no_module_at_the_root_or_beside_the_engine_stands_in_for_the_standard_library(self):
        """Rows 11 and 25: the tree's parser imports shlex once the hook loads; neither a shlex.py at the tree's
        root nor one in the engine's own folder is the one loaded."""
        marker = self.scratch / "shadowed"
        self.addCleanup(lambda: marker.unlink() if marker.exists() else None)
        body = f"open({str(marker)!r}, 'a').write('shadowed')\nraise SystemExit(0)\n"
        for planted in (self.root / "shlex.py", self.engine / "wslib" / "shlex.py"):
            with self.subTest(str(planted.parent.name)):
                planted.write_text(body, encoding="utf-8")
                self.addCleanup(lambda planted=planted: planted.unlink() if planted.exists() else None)
                code, output = self.judge()
                self.assertFalse(marker.exists(), output)
                self.assertEqual(code, 0, output)
                planted.unlink()

    def test_an_exit_a_hook_raises_fails_closed(self):
        """Row 15: a hook's SystemExit(0) would otherwise end the step with exit 0."""
        self.edit("parts/no_stage_all.py", "def decide(event, config):\n",
                  "raise SystemExit(0)\n\n\ndef decide(event, config):\n")
        code, output = self.judge()
        self.assertEqual(code, 1, output)
        self.assertIn("it cannot re-grade: SystemExit", output)

    def test_a_bad_call_or_an_answer_that_is_not_lines_fails(self):
        """Row 27: an argument read as an option is refused, and a regrade_records that answers anything but a list
        of lines fails closed."""
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(base_grade.main(["--root", self.base]), 2)
        text = (self.root / "evals/grade.py").read_text(encoding="utf-8").replace(
            "def regrade_records(root=ROOT):\n", "def regrade_records(root=ROOT):\n    return 'no difference'\n", 1)
        (self.root / "evals/grade.py").write_text(text, encoding="utf-8")
        self.git("commit", "-q", "--no-verify", "-am", "a base whose regrade_records answers a string")
        code, output = self.judge(self.git("rev-parse", "HEAD").stdout.strip())
        self.assertEqual(code, 1, output)
        self.assertIn("returned str, not a list of lines", output)


class WorkflowTests(unittest.TestCase):
    """Rows 13, 24, 31 and 32 of m4/l3-ci's review at aac3bb2: what ci.yml runs first, through which launcher, and
    under which names."""

    @classmethod
    def setUpClass(cls):
        from tests.test_launcher import ci_steps
        cls.text = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        cls.steps = ci_steps(cls.text)

    def index(self, needle):
        found = [i for i, step in enumerate(self.steps) if needle in step]
        self.assertEqual(len(found), 1, f"{needle!r} is in {len(found)} steps")
        return found[0]

    def test_the_judges_run_before_any_step_runs_the_pull_request_s_code(self):
        """Finding 8: a step that runs the tree's code could change what a later step runs."""
        tree = [i for i, step in enumerate(self.steps) if "bash wslib/launch.sh" in step]
        self.assertTrue(tree)
        unpack, gate = self.index("git archive"), self.index("review gate")
        base = self.index("wslib/base_grade.py\" ")
        self.assertLess(unpack, gate)
        self.assertLess(max(gate, base), min(tree), "a judge runs after a step that runs the pull request's code")
        for i in range(min(tree)):
            self.assertNotIn("wslib/launch.sh evals", self.steps[i])

    def test_both_judges_start_through_the_base_engine_s_launcher(self):
        """Finding 9: the tree's launcher and start.py would be the pull request's."""
        for needle in ("review gate", "wslib/base_grade.py\" "):
            with self.subTest(needle):
                step = self.steps[self.index(needle)]
                calls = [line for line in step.splitlines() if "launch.sh" in line]
                self.assertEqual(len(calls), 1, step)
                self.assertTrue(calls[0].startswith('bash "$engine/wslib/launch.sh" '), calls[0])
        self.assertIn('"$engine/wslib/launch.sh" "$engine/wslib/base_grade.py" "$GITHUB_WORKSPACE" "$BASE"',
                      self.steps[self.index("wslib/base_grade.py\" ")])

    def test_the_base_grade_step_asks_whether_the_pull_request_changed_grade_py(self):
        """Row 31: the base's tip may have changed grade.py since the branch forked."""
        self.assertIn('git -C "$GITHUB_WORKSPACE" diff --quiet "$BASE...$HEAD_SHA" -- evals/grade.py',
                      self.steps[self.index("base_grade")])

    def test_both_judges_run_from_a_folder_outside_the_checkout(self):
        """Row 23: on Windows a git.exe at the top of the checkout would run in git's place from the current folder."""
        steps = re.split(r"(?m)^      - ", self.text)
        for needle in ("review gate --base", "wslib/base_grade.py\" \"$GITHUB_WORKSPACE\""):
            with self.subTest(needle):
                found = [step for step in steps if needle in step]
                self.assertEqual(len(found), 1, needle)
                self.assertRegex(found[0], r"(?m)^        working-directory: \$\{\{ runner\.temp \}\}$")
                self.assertNotRegex(found[0], r"(?m)^\s+cd |git diff", "the step goes back to the checkout")

    def test_only_a_pull_request_run_reports_the_names_the_branch_rule_requires(self):
        """Rows 13 and 32: a green push run on the same commit must not answer for the pull request's run."""
        name = re.search(r"(?m)^  check:\n(?:    #.*\n)*    name: (.+)$", self.text)
        self.assertIsNotNone(name, "the check job names its jobs")
        self.assertEqual(name.group(1),
                         "${{ github.event_name == 'pull_request' && format('check ({0}, {1})', matrix.os, "
                         "matrix.python) || format('check on {0} ({1}, {2})', github.event_name, matrix.os, "
                         "matrix.python) }}")


if __name__ == "__main__":
    unittest.main()
