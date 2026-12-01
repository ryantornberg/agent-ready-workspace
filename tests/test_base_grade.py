"""CI's base-commit judge of a grade.py change, wslib/base_grade.py (Q117; findings 1, 4, 5 and 9 of m4/l3-ci's
review at b9b59f6).

The base commit's grade.py judges only the runs the base holds, by path and content; a run recorded since then is
left to the tree's own grade.py. It runs the base's text once, never the checkout's, and it starts from the base's
engine with no folder of the pull request on the import path. Run in a copy of this repository's evals/, parts/
and wslib/, committed as its own base.

Run: python3 -m unittest discover -b tests
"""
import json
import os
import pathlib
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
        new = {"evals/runs/x/guided-16.json"}
        arms = {("evals/runs/x/record.json", "guided")}
        line = "evals/runs/{}/record.json: {}"
        for text, stands in ((line.format("x", "guided guided-1.json: g is recorded as True and grades as False"), True),
                             (line.format("x", "guided guided-16.json: g is recorded as True and grades as False"), False),
                             (line.format("x", "guided guided-16.json: cannot be graded: unknown type"), False),
                             (line.format("x", "guided: the counts per grader differ from the runs"), False),
                             (line.format("x", "bare: the counts per grader differ from the runs"), True),
                             (line.format("x", "the transcripts on disk are not the ones the record lists"), True),
                             (line.format("x", "cannot be read with its case: No such file: 'a.json'"), True),
                             (line.format("y", "guided guided-1.json: g is recorded as True and grades as False"), False),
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
        records, new = base_grade.held(self.root, self.base)
        self.assertEqual(new, {f"{NIGHTLY}/bare-2.json", f"{NIGHTLY}/bare-16.json"})
        self.assertIn(f"{NIGHTLY}/record.json", records)


if __name__ == "__main__":
    unittest.main()
