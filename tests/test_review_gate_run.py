"""M4 slice L3: the recorded runs of criteria 38 and 40, and their replay.

Each run builds a scratch copy of this repository's tracked files, committed on main, whose `origin` reads as
github.com/o/r for gh while its push URL is a local bare repository, so a push lands on the scratch remote and
nothing reaches GitHub. It runs the real commands: `ws.py hook` with an agent tool's payload, as the agent tools call
it; `ws.py review collect`, `review mark`, `review status` and `review gate`; and `ws.py ready` and `ws.py merge`'s
code in-process with gh's answers made up, since a gh call would reach GitHub. Reviewers' transcripts are the ones
L2's tests build from recorded rows (tests/test_review_collect.py), written under a scratch home folder.

tests/records/review-gate-run.json (criterion 40), tests/records/review-mark-forgery.json (criterion 38) and
tests/records/merge-policy-run.json (criterion 45, M4 slice L6) hold what each step printed and how it exited, with
the scratch folder and commit ids redacted. The replay runs each
scenario again and checks every step against its record. Set WS_RECORD_RUNS=1 to write the records again.

Run: python3 -m unittest tests.test_review_gate_run -b
"""
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from wslib import merge  # noqa: E402
from wslib import review as reviews  # noqa: E402
from wslib import teachback  # noqa: E402
from tests.test_review_collect import NONE, REPLY, Collecting  # noqa: E402
from tests.test_teach_back import COVERED, Grader  # noqa: E402

RECORDS = ROOT / "tests" / "records"
GIT_VARIABLES = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY", "GIT_PREFIX",
                 "GIT_COMMON_DIR", "CLAUDECODE", "WS_DISPATCH")


def tracked(source=ROOT):
    names = subprocess.run(["git", "-C", str(source), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                           capture_output=True, check=True).stdout
    return [n for n in names.decode("utf-8").split("\0") if n and (source / n).is_file()]


class Scenario(Collecting):
    """A scratch copy of this repository on main, a bare remote, and the branch m4/demo with an engine change."""

    BRANCH = "m4/demo"
    POLICY = {"github.com/o/r": "agent"}    # the scratch's merge policy: agents publish and merge, as here (L6)

    def setUp(self):       # not Collecting's: the scratch here is a copy of this repository, not a small workspace
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.scratch = pathlib.Path(folder.name).resolve()
        self.root, self.home, self.count = self.scratch / "ws", self.scratch / "home", 0
        for name in tracked():
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / name, target)
        self.write("outward-repos.json", json.dumps({"repositories": ["github.com/o/r"]}) + "\n")
        self.set_policy(self.POLICY)
        for path in (self.root / "docs/records/reviews").glob("*"):
            shutil.rmtree(path)
        self.git("init", "-q", "-b", "main")
        self.git("config", "core.hooksPath", "/dev/null")
        self.git("add", "--all")
        self.git("commit", "-q", "--no-verify", "-m", "scratch copy")
        self.base = self.head()
        self.origin = self.scratch / "origin.git"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(self.origin)], check=True, capture_output=True)
        self.git("remote", "add", "origin", "https://github.com/o/r.git")
        self.git("config", "remote.origin.pushurl", str(self.origin))
        self.git("push", "-q", "--no-verify", "origin", "main")
        self.git("checkout", "-q", "-b", self.BRANCH)
        self.commit("wslib/prcalls.py", (self.root / "wslib/prcalls.py").read_text(encoding="utf-8") + "# demo\n")
        self.tip = self.head()
        self.git("push", "-q", "--no-verify", "-u", "origin", self.BRANCH)
        self.steps = []

    def set_policy(self, found):
        """Write the review_gate entry's merge_policy into the working copy's manifest."""
        manifest = json.loads((self.root / "workspace.json").read_text(encoding="utf-8"))
        next(p for p in manifest["parts"] if p.get("use") == "review_gate")["merge_policy"] = found
        self.write("workspace.json", json.dumps(manifest, indent=2) + "\n")

    def commit(self, name, text):
        self.write(name, text)
        self.git("add", "--", name)
        self.git("commit", "-q", "--no-verify", "-m", name)

    def env(self):
        env = {k: v for k, v in os.environ.items() if k not in GIT_VARIABLES and not k.startswith("GIT_CONFIG")}
        env["HOME"] = str(self.home)
        env["USERPROFILE"] = str(self.home)      # Windows: Python's home folder is USERPROFILE, not HOME
        return env

    def redact(self, text):
        for place, name in ((self.root, "/scratch/ws"), (self.scratch, "/scratch")):    # Windows prints either slash
            text = text.replace(str(place), name).replace(str(place).replace("\\", "/"), name)
        return re.sub(r"\b[0-9a-f]{7,40}\b", "<sha>", text)

    def step(self, name, argv, stdin=None):
        done = subprocess.run([sys.executable, str(self.root / "ws.py"), *argv], cwd=str(self.root),
                              capture_output=True, text=True, input=stdin, env=self.env(), timeout=300)
        out = self.redact((done.stdout + done.stderr).strip())
        self.steps.append({"step": name, "command": "python3 ws.py " + " ".join(argv), "exit": done.returncode,
                           "output": out.splitlines()[:6]})
        return done.returncode, out

    def hook(self, name, command):
        payload = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": command},
                   "cwd": str(self.root), "session_id": "recorded-run"}
        code, out = self.step(name, ["hook", "before-shell", "--tool", "claude-code"], json.dumps(payload))
        self.steps[-1]["command"] = command
        return code, out

    def edit(self, name, path):
        payload = {"hook_event_name": "PreToolUse", "tool_name": "Write",
                   "tool_input": {"file_path": str(self.root / path), "content": "{}"},
                   "cwd": str(self.root), "session_id": "recorded-run"}
        code, out = self.step(name, ["hook", "before-edit", "--tool", "claude-code"], json.dumps(payload))
        self.steps[-1]["command"] = f"Write {path}"
        return code, out

    def note(self, name, code, out):
        self.steps.append({"step": name, "command": "(in-process)", "exit": code,
                           "output": self.redact(out).splitlines()[:6]})

    def review(self, reply=NONE):
        """A code session at the tip, which is also its whole-branch pass; collect it; commit and push the records."""
        self.session(values=self.values(), reply=reply, branch=self.BRANCH)
        code, _ = self.step("collect", ["review", "collect"])
        self.assertEqual(code, 0, self.steps[-1])
        self.git("add", "--", "docs/records/reviews")
        self.git("commit", "-q", "--no-verify", "-m", "docs: the review's records")
        self.git("push", "-q", "--no-verify", "origin", self.BRANCH)

    def mark(self):
        code, _ = self.step("mark", ["review", "mark"])
        self.assertEqual(code, 0, self.steps[-1])
        self.git("add", "--", "docs/records/reviews/marks")
        self.git("commit", "-q", "--no-verify", "-m", "docs: the review mark")
        self.git("push", "-q", "--no-verify", "origin", self.BRANCH)

    def replay(self, record_name, what):
        path = RECORDS / record_name
        if os.environ.get("WS_RECORD_RUNS"):
            path.write_text(json.dumps({"what": what, "steps": self.steps}, indent=1, ensure_ascii=False) + "\n",
                            encoding="utf-8")
        record = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual([s["step"] for s in self.steps], [s["step"] for s in record["steps"]])
        for now, then in zip(self.steps, record["steps"]):
            with self.subTest(then["step"]):
                self.assertEqual(now["exit"], then["exit"], now)
                for line in then["output"][:2]:
                    self.assertIn(line, "\n".join(now["output"]), now)


class GateRun(Scenario):
    """Criterion 40: the gate at a pull request's creation, publish and merge, and in CI."""

    def gh(self, draft):
        head = self.head()
        main = self.git("rev-parse", "main").strip()
        view = {"number": 5, "state": "OPEN", "isDraft": draft, "baseRefName": "main", "headRefName": self.BRANCH,
                "headRefOid": head, "isCrossRepository": False, "url": "https://github.com/o/r/pull/5"}

        def call(words):
            if words[:3] == ["gh", "pr", "view"] and "baseRefName,baseRefOid,headRefOid" in words:
                return 0, json.dumps({"baseRefName": "main", "baseRefOid": main, "headRefOid": head}), ""
            if words[:3] == ["gh", "pr", "view"]:
                return 0, json.dumps(view), ""
            if words[:3] == ["gh", "pr", "ready"]:
                return 0, "", ""
            if words[:2] == ["gh", "api"] and words[-1] == "repos/o/r":
                return 0, json.dumps({"default_branch": "main"}), ""
            raise AssertionError(f"a gh call the gate should have stopped before: {words}")
        return call

    def test_the_recorded_gate_run(self):
        create = "gh pr create --draft --title 'feat: demo' --body 'A demo.'"
        code, out = self.hook("gh pr create --draft, no mark", create)
        self.assertEqual(code, 2)
        self.assertIn("reads none", out)
        code, out = self.hook("gh pr create without --draft", "gh pr create --title 'feat: demo' --body 'A demo.'")
        self.assertIn("opens as a draft", out)
        code, out = self.step("CI's gate, no mark", ["review", "gate", "--base", "main", "--head", "HEAD"])
        self.assertEqual(code, 1)
        self.review(REPLY)
        self.mark()
        code, out = self.hook("gh pr create --draft, marked", create)
        self.assertEqual(code, 0, out)
        code, out = self.step("CI's gate, marked, from the base's engine",
                              ["review", "gate", "--from-base", "--base", "main", "--head", "HEAD"])
        self.assertEqual(code, 0, out)
        self.assertIn("reads reviewed", out)
        said = []
        code = merge.ready(self.root, 5, call=self.gh(True), say=said.append)
        self.note("ws.py ready, marked", code, "\n".join(said))
        self.assertEqual(code, 0, said)
        self.commit("wslib/prcalls.py", (self.root / "wslib/prcalls.py").read_text(encoding="utf-8") + "# more\n")
        self.git("push", "-q", "--no-verify", "origin", self.BRANCH)
        code, out = self.hook("gh pr create --draft, a code commit past the mark", create)
        self.assertEqual(code, 2)
        self.assertIn("reads delta", out)
        code, out = self.step("CI's gate, a code commit past the mark",
                              ["review", "gate", "--from-base", "--base", "main", "--head", "HEAD"])
        self.assertEqual(code, 1)
        said = []
        code = merge.ready(self.root, 5, call=self.gh(True), say=said.append)
        self.note("ws.py ready, a code commit past the mark", code, "\n".join(said))
        self.assertEqual(code, 1)
        said = []
        code = merge.merge(self.root, 5, call=self.gh(False), say=said.append)
        self.note("ws.py merge, a code commit past the mark", code, "\n".join(said))
        self.assertEqual(code, 1)
        self.assertIn("reads delta", "\n".join(said))
        self.hook("gh pr ready", "gh pr ready 5")
        self.hook("gh pr merge", "gh pr merge 5 --merge")
        self.hook("gh api merge", "gh api -X PUT repos/o/r/pulls/5/merge -f merge_method=merge")
        self.tip = self.head()
        self.session(values=self.values(), reply=NONE, branch=self.BRANCH, resumed=True)
        code, out = self.step("collect, a resumed reviewer", ["review", "collect"])
        self.assertEqual(code, 1)
        self.assertIn("person's turns", out)
        self.replay("review-gate-run.json", "Criterion 40 of the M4 plan, run on a scratch copy of this repository at "
                    "slice L3, whose origin reads as github.com/o/r and pushes to a local bare repository. Exits: 2 is "
                    "a hook's refusal, 1 a command's.")


class ForgeryRun(Scenario):
    """Criterion 38: a forged mark reads none, and the guards refuse an agent's writes to the evidence."""

    def test_the_recorded_forgery_run(self):
        self.review()
        self.mark()
        code, out = self.step("status, marked", ["review", "status"])
        self.assertIn("Status: reviewed", out)
        mark_file = next((self.root / "docs/records/reviews/marks").glob("*/*.json"))
        original = mark_file.read_text(encoding="utf-8")
        data = json.loads(original)
        mark_file.write_text(json.dumps(dict(data, fingerprint="0" * 64), indent=1), encoding="utf-8")
        code, out = self.step("status, a mark edited by hand", ["review", "status"])
        self.assertIn("Status: none", out)
        self.assertIn("edited by hand", out)
        mark_file.write_text(original, encoding="utf-8")
        self.commit("wslib/prcalls.py", (self.root / "wslib/prcalls.py").read_text(encoding="utf-8") + "# more\n")
        moved = mark_file.with_name(f"{self.head()[:12]}.json")
        moved.write_text(json.dumps(dict(data, tip=self.head()), indent=1), encoding="utf-8")
        code, out = self.step("status, a mark copied to another commit", ["review", "status"])
        self.assertIn("Status: delta", out)     # the real mark, at an ancestor, still stands; the copy does not
        self.assertIn("does not stand", out)
        moved.unlink()
        self.git("reset", "-q", "--hard", "HEAD~1")
        completion = self.root / data["completion_record"]
        completion.unlink()
        code, out = self.step("status, no completion record behind the mark", ["review", "status"])
        self.assertIn("Status: none", out)
        self.assertIn("no completion record is behind it", out)
        self.git("checkout", "-q", "--", data["completion_record"])
        for path in (data["completion_record"], mark_file.relative_to(self.root).as_posix(),
                     "docs/records/reviews/dispatches/m4-demo/cap.json"):
            code, out = self.edit(f"an edit tool's write to {path.split('/')[3]}", path)
            self.assertEqual(code, 2, out)
        transcript = next((self.home / ".claude" / "projects").glob("*/*.jsonl"))
        for command in (f"rm {data['completion_record']}",
                        f"cp /dev/null {mark_file.relative_to(self.root).as_posix()}",
                        f"truncate -s 0 {transcript.as_posix()}"):
            code, out = self.hook(f"a shell write: {command.split()[0]}", command)
            self.assertEqual(code, 2, out)
        code, out = self.step("status, after the refused writes", ["review", "status"])
        self.assertIn("Status: reviewed", out)
        self.replay("review-mark-forgery.json", "Criterion 38 of the M4 plan, run on a scratch copy of this repository "
                    "at slice L3. Exits: 2 is a hook's refusal.")


class Terminal(io.StringIO):
    def isatty(self):
        return True


class MergePolicyRun(Scenario):
    """Criterion 45: in a person repository, an agent's ws.py ready waits for a passed teach-back mark at the head and
    its ws.py merge is refused; in every repository, an agent's gh pr ready and gh pr merge are refused."""

    POLICY = {}          # no entry for github.com/o/r, so it reads as person
    gh = GateRun.gh

    def from_a(self, stdin, environ):
        """The gate, as a caller with this standard input and environment runs it."""
        return lambda root, base, head, **kw: merge.review_gate(root, base, head, stdin=stdin,
                                                                 **dict(kw, environ=environ))

    def teach_back(self):
        """A person's teach-back at the head, graded by a stand-in agent tool; commit and push its records."""
        tool = Grader(tempfile.mkdtemp(dir=self.scratch), self.home, COVERED)
        lines, said = ["It adds a comment.", "."], []
        code = teachback.run(self.root, ask=lambda prompt="": lines.pop(0), adapter=tool, out=said.append)
        self.note("ws.py teach-back, a stand-in person and grader", code, said[-1])
        self.assertEqual(code, 0, said)
        self.git("add", "--", "docs/records/reviews")
        self.git("commit", "-q", "--no-verify", "-m", "docs: the teach-back")
        self.git("push", "-q", "--no-verify", "origin", self.BRANCH)

    def test_the_recorded_merge_policy_run(self):
        self.review(REPLY)
        self.mark()
        said = []
        code = merge.ready(self.root, 5, call=self.gh(True), say=said.append)
        self.note("ws.py ready, person, no teach-back mark", code, "\n".join(said))
        self.assertEqual(code, 1, said)
        self.assertIn("merge policy is person", "\n".join(said))
        self.assertIn("teach-back", "\n".join(said))
        self.teach_back()
        said = []
        code = merge.ready(self.root, 5, call=self.gh(True), say=said.append)
        self.note("ws.py ready, person, a passed teach-back mark", code, "\n".join(said))
        self.assertEqual(code, 0, said)
        code, out = self.hook("ws.py merge, person", "python3 ws.py merge 5")
        self.assertEqual(code, 2, out)
        self.assertIn("merge policy is person", out)
        said = []
        code = merge.merge(self.root, 5, call=self.gh(False), say=said.append,
                           gate=self.from_a(io.StringIO(), dict(os.environ, CLAUDECODE="1")))
        self.note("ws.py merge's own check, person, in an agent's session", code, "\n".join(said))
        self.assertEqual(code, 1, said)
        self.assertIn("from a terminal", "\n".join(said))
        base = self.git("rev-parse", "main").strip()
        person = {key: value for key, value in os.environ.items() if key not in reviews.AGENT_MARKERS}
        refused = self.from_a(Terminal(), person)(self.root, base, self.head(), merging=True)
        self.note("ws.py merge's own check and the gate, person, at a terminal", 1 if refused else 0,
                  "\n".join(refused) or "passes: a person merges")
        self.assertEqual(refused, [])
        for policy in ("person", "agent"):
            if policy == "agent":
                self.set_policy({"github.com/o/r": "agent"})
                code, out = self.hook("ws.py merge, agent", "python3 ws.py merge 5")
                self.assertEqual(code, 0, out)
            for command in ("gh pr ready 5", "gh pr merge 5", "gh pr merge 5 --merge",
                            "gh api -X PUT repos/o/r/pulls/5/merge -f merge_method=merge"):
                code, out = self.hook(f"{command.split(' -f')[0]}, {policy}", command)
                self.assertEqual(code, 2, out)
        self.replay("merge-policy-run.json", "Criterion 45 of the M4 plan, run on a scratch copy of this repository "
                    "at slice L6, whose origin reads as github.com/o/r and pushes to a local bare repository, with no "
                    "merge_policy entry for it, so it reads as person; the last steps set it to agent in the working "
                    "copy's manifest, which the hook reads. Run again at slice L5: the teach-back mark is one that "
                    "ws.py teach-back wrote, with a list of lines in the person's place and a stand-in agent tool in "
                    "the grader's, and the base's engine reads it. Exits: 2 is a hook's refusal, 1 a command's.")


class BaseEngineTests(Scenario):
    """M4 slice L6, review round 1: `--ready` through a real base engine, not a stand-in, in a `person` scratch."""

    POLICY = {}

    def test_the_base_s_engine_asks_a_person_repository_for_the_teach_back(self):
        code, out = self.step("gate from base", ["review", "gate", "--base", self.base, "--head", self.tip,
                                                 "--publishing", "--ready", "--from-base"])
        self.assertEqual(code, 1, out)
        self.assertIn("merge policy is person", out)
        self.assertIn("teach-back", out)

    def test_a_base_engine_from_before_l6_says_a_person_publishes(self):
        self.git("checkout", "-q", "main")
        runner = (self.root / "wslib/runner.py").read_text(encoding="utf-8")
        start = runner.index('    gate.add_argument("--ready"')
        end = runner.index("\n", runner.index('"the head also needs a passed teach-back mark")'))
        self.commit("wslib/runner.py", runner[:start] + runner[end + 1:])
        base = self.head()
        self.git("checkout", "-q", self.BRANCH)
        refused = merge.review_gate(self.root, base, self.tip, ready=True)
        self.assertEqual(len(refused), 1, refused)
        self.assertIn("no merge policy", refused[0])
        self.assertIn("a person publishes", refused[0])


if __name__ == "__main__":
    unittest.main()
