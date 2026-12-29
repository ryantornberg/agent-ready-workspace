"""M4 slice L6: the merge policy. Criterion 44, and criterion 45's unit half.

The policy is read from the `review_gate` part's manifest entry (wslib/policy.py, and wslib/merge.py's
`merge_policy` at a commit). In a `person` repository,
`ws.py ready` publishes only with a passed teach-back mark at the head, which the base's engine reads
(wslib/mark.py, `gate` with `ready`), and `ws.py merge` refuses a caller that is not a person at a terminal.
TeachBackGateTests writes real teach-back marks, graded by a stand-in agent tool; the other tests that show a publish
with one give the gate a stand-in reader. The hook's half is in parts/review_gate.cases.json, and the recorded run is tests/test_review_gate_run.py's.

Run: python3 -m unittest tests.test_merge_policy -b
"""
import io
import json
import os
import pathlib
import shutil
import sys
import tempfile
import types
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from parts import outward_list  # noqa: E402
from parts import outward_write  # noqa: E402
from parts import review_gate  # noqa: E402
from wslib import mark as mk  # noqa: E402
from wslib import merge  # noqa: E402
from wslib import parts as partlib  # noqa: E402
from wslib import policy  # noqa: E402
from wslib import review as reviews  # noqa: E402
from wslib import runner  # noqa: E402
from wslib import shellfacts  # noqa: E402
from wslib import teachback  # noqa: E402
from tests.test_review_mark import Marked, quiet  # noqa: E402
from tests.test_teach_back import COVERED, Grader  # noqa: E402

THIS = "github.com/ryantornberg/agent-ready-workspace"
LISTED = [policy.place("github.com/o/r")]


def places(*names):
    return [policy.place(name) for name in names]


def key(name):
    """A repository's name as the policy compares it: host and path, without regard to case."""
    found = policy.place(name)
    return found["host"].lower(), found["path"].lower()


def entry_of(manifest):
    return next(e for e in manifest["parts"] if e.get("use") == "review_gate").get("merge_policy", {})


class Terminal(io.StringIO):
    def isatty(self):
        return True


def passed(repo, head, base):
    """A stand-in for a passed teach-back mark at the head."""
    return "passed", f"a stand-in teach-back mark passed at {head[:12]}"


class ReadTests(unittest.TestCase):
    def test_a_repository_with_no_entry_reads_as_person(self):
        self.assertEqual(policy.read({}, "github.com/o/r", LISTED)[0], "person")
        self.assertEqual(policy.read({"github.com/o/other": "agent"}, "github.com/o/r", LISTED)[0], "person")
        self.assertIn("no entry for github.com/o/r", policy.read({}, "github.com/o/r", LISTED)[1])

    def test_an_agent_entry_reads_as_agent_by_host_and_path_without_regard_to_case(self):
        self.assertEqual(policy.read({"github.com/o/r": "agent"}, "github.com/o/r", LISTED)[0], "agent")
        self.assertEqual(policy.read({"GitHub.com/O/R.git": "agent"}, "github.com/o/r", places("github.com/O/r.git"))[0], "agent")
        self.assertEqual(policy.read({"github.com/o/r": "agent"}, "gitlab.com/o/r", places("gitlab.com/o/r"))[0], "person")

    def test_a_value_that_is_neither_word_reads_as_person_and_says_so(self):
        who, why = policy.read({"github.com/o/r": "agnet"}, "github.com/o/r", LISTED)
        self.assertEqual(who, "person")
        self.assertIn("'agnet'", why)
        self.assertEqual(policy.read({"github.com/o/r": True}, "github.com/o/r", LISTED)[0], "person")

    def test_a_map_that_is_not_a_map_or_no_origin_reads_as_person(self):
        self.assertEqual(policy.read(["github.com/o/r"], "github.com/o/r", LISTED)[0], "person")
        self.assertEqual(policy.read({"github.com/o/r": "agent"}, None, LISTED)[0], "person")
        self.assertEqual(policy.read({"github.com/o": "agent"}, "github.com/o", places("github.com/o"))[0], "person")

    def test_an_agent_entry_for_a_repository_the_outward_write_list_does_not_name_reads_as_person(self):
        who, why = policy.read({"github.com/o/r": "agent"}, "github.com/o/r", [])
        self.assertEqual(who, "person")
        self.assertIn("never widens where agents may write", why)
        self.assertEqual(policy.read({"github.com/o/r": "agent"}, "github.com/o/r", places("github.com/o/r2"))[0], "person")
        self.assertEqual(policy.read({"github.com/o/r": "person"}, "github.com/o/r", [])[0], "person")

    def test_a_list_entry_matches_the_origin_without_regard_to_case_as_the_fact_keeps_it(self):
        fact = [{"host": "github.com", "owner": "O", "name": "R", "path": "O/R"}]     # the case the list wrote
        self.assertEqual(policy.read({"github.com/o/r": "agent"}, "github.com/o/r", fact)[0], "agent")
        listed, why = shellfacts.list_entries({"repositories": ["github.com/O/R"]}, "a list")
        self.assertIsNone(why)
        self.assertEqual(policy.read({"github.com/o/r": "agent"}, "github.com/o/r", listed)[0], "agent")

    def test_two_entries_for_one_repository_that_disagree_read_as_person_in_either_order(self):
        for first, second in (("person", "agent"), ("agent", "person")):
            with self.subTest(first=first):
                who, why = policy.read({"github.com/o/r": first, "GitHub.com/O/R": second}, "github.com/o/r", LISTED)
                self.assertEqual(who, "person")
                self.assertIn("more than once", why)
        self.assertEqual(policy.read({"github.com/o/r": "agent", "GitHub.com/O/R": "agent"}, "github.com/o/r",
                                     LISTED)[0], "agent")


class ListFileTests(unittest.TestCase):
    """Which file the runner reads as the outward-write list: the one `outward_write` or `outward_list` names, whatever
    another hook that needs the fact sets and wherever it stands."""

    def setUp(self):
        self.root = pathlib.Path(os.path.realpath(tempfile.mkdtemp(prefix="policy-list-")))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        for name, repository in ((shellfacts.LIST_DEFAULT, "github.com/o/default"), ("other.json", "github.com/o/r"),
                                 ("decoy.json", "github.com/o/decoy")):
            (self.root / name).write_text(json.dumps({"repositories": [repository]}), encoding="utf-8")
        environment = mock.patch.dict(os.environ, {"WS_OUTWARD_LIST": str(self.root / "none.json")})
        environment.start()
        self.addCleanup(environment.stop)

    def before_shell(self, *hooks):
        cwd = self.root.as_posix()
        return runner.shell_event(self.root, {"command": "ls", "cwd": cwd}, hooks, None, cwd)["repositories"]

    def before_edit(self, *hooks):
        """The fact the first hook is given, through the runner's own before-edit route."""
        seen = []
        hooks[0].decide = lambda event: seen.append(event["repositories"])
        hooks[-1].decide = lambda event: "stop here, so the ledger records nothing"
        args = types.SimpleNamespace(event="before-edit", tool=None)
        with mock.patch.object(partlib, "load_manifest", return_value={}), \
                mock.patch.object(partlib, "load_hooks", return_value=list(hooks)), \
                mock.patch.object(sys, "stdin", io.StringIO('{"version": 1, "path": "a.md"}')), \
                mock.patch.object(sys, "stderr", io.StringIO()):
            self.assertEqual(runner._command_hook(self.root, args), 2)
        return seen[0]

    def test_before_a_shell_command_the_list_is_outward_write_s(self):
        for config in ({"merge_policy": {}}, {"merge_policy": {}, "list": "decoy.json"}):
            gate = partlib.Part("review_gate", review_gate, [], config)
            write = partlib.Part("outward_write", outward_write, [], {"list": "other.json"})
            for hooks in ((gate, write), (write, gate)):
                with self.subTest(config=config, first=hooks[0].name):
                    found = self.before_shell(*hooks)
                    self.assertEqual(found["file"], "other.json")
                    self.assertEqual([entry["name"] for entry in found["repositories"]], ["r"])
        self.assertEqual(self.before_shell(gate)["file"], shellfacts.LIST_DEFAULT)

    def test_before_an_edit_the_list_is_outward_list_s(self):
        for config in ({}, {"list": "decoy.json"}):
            with self.subTest(config=config):
                first = partlib.Part("another", types.SimpleNamespace(KIND="hook", NEEDS=("repositories",)), [], config)
                found = self.before_edit(first, partlib.Part("outward_list", outward_list, [], {"list": "other.json"}))
                self.assertEqual(found["file"], "other.json")
                self.assertEqual([entry["name"] for entry in found["repositories"]], ["r"])

    def test_a_list_that_is_not_text_names_no_file_and_lists_nothing(self):
        for name in (5, None, ["other.json"]):
            with self.subTest(name=name):
                found = self.before_shell(partlib.Part("outward_write", outward_write, [], {"list": name}))
                self.assertEqual(found["repositories"], [])
                self.assertIn("not a file name", found["unresolved"])


class ThisRepositoryTests(unittest.TestCase):
    """Criterion 44, in this repository: the tests stay in the kit, so an instance's list is not held to it."""

    def setUp(self):
        self.manifest = json.loads((ROOT / "workspace.json").read_text(encoding="utf-8"))
        self.found = entry_of(self.manifest)
        self.listed = json.loads((ROOT / "outward-repos.json").read_text(encoding="utf-8"))["repositories"]

    def test_every_repository_the_tracked_list_names_has_an_entry(self):
        for repository in self.listed:
            with self.subTest(repository):
                self.assertIn(key(repository), {key(name) for name in self.found})

    def test_every_entry_names_a_repository_of_the_tracked_list_so_none_comes_from_the_private_one(self):
        listed = {key(name) for name in self.listed}
        for name, value in self.found.items():
            with self.subTest(name):
                self.assertIn(key(name), listed)
                self.assertIn(value, policy.POLICIES)

    def test_no_entry_names_a_repository_of_the_list_kept_outside_the_repository(self):
        """Skipped where the machine keeps no such list, as in CI. There the test above holds the clause: every entry
        names a repository of the tracked list, so an entry could name a private one only if a repository were on
        both lists, which this test checks where the private list exists."""
        private = shellfacts.private_list()
        if not os.path.isfile(private):
            self.skipTest(f"no list at {private} on this machine")
        names = json.loads(pathlib.Path(private).read_text(encoding="utf-8-sig")).get("repositories") or []
        kept = {key(name) for name in names}
        self.assertFalse(kept & {key(name) for name in self.found})

    def test_this_repository_is_agent(self):
        self.assertEqual(policy.read(self.found, THIS, places(*self.listed))[0], "agent")


class Policy(Marked):
    """A marked branch in a repository whose origin reads as github.com/o/r; the base's manifest sets its policy."""

    POLICY = None

    def setUp(self):
        super().setUp()
        self.marked()
        if self.POLICY is not None:
            self.set_policy(self.POLICY)
        self.git("remote", "set-url", "origin", "git@github.com:o/r.git")

    def set_policy(self, found, branch="main"):
        """Commit a review_gate entry with this merge_policy on branch, and come back to work."""
        self.git("checkout", "-q", branch)
        manifest = json.loads((self.root / "workspace.json").read_text(encoding="utf-8"))
        manifest["parts"] = [p for p in manifest["parts"] if p.get("use") != "review_gate"]
        manifest["parts"].append({"use": "review_gate", "why": "a test sets the merge policy", "merge_policy": found})
        self.write("workspace.json", json.dumps(manifest))
        self.write("outward-repos.json", json.dumps({"repositories": ["github.com/o/r"]}))
        self.git("add", "--", "workspace.json", "outward-repos.json")
        self.git("commit", "-q", "-m", "the merge policy")
        self.git("checkout", "-q", "work")

    def gate(self, **kw):
        return mk.gate(self.root, "main", "HEAD", publishing=True, **kw)

    def gh(self, draft, base="main", tip=None, moved=None):
        """gh's answers for pull request 5, from work into base. tip: the commit GitHub has at main, the default
        branch, when it is not this clone's. moved: the base the pull request has by gh's second answer."""
        head = self.head()
        view = {"number": 5, "state": "OPEN", "isDraft": draft, "baseRefName": base, "headRefName": "work",
                "headRefOid": head, "isCrossRepository": False, "url": "u"}
        moved = moved or base
        oids = {"baseRefName": moved, "baseRefOid": self.git("rev-parse", moved).strip(), "headRefOid": head}
        main = {"name": "main", "commit": {"sha": tip or self.git("rev-parse", "main").strip()}}
        calls = []

        def call(words):
            calls.append(list(words))
            if words[:3] == ["gh", "pr", "view"] and "baseRefName,baseRefOid,headRefOid" in words:
                return 0, json.dumps(oids), ""
            if words[:3] == ["gh", "pr", "view"]:
                return 0, json.dumps(view), ""
            if words[:3] == ["gh", "pr", "ready"]:
                return 0, "", ""
            if words[:2] == ["gh", "api"] and words[-1] == "repos/o/r":
                return 0, json.dumps({"default_branch": "main"}), ""
            if words[:2] == ["gh", "api"] and words[-1] == "repos/o/r/branches/main":
                return 0, json.dumps(main), ""
            raise AssertionError(f"a gh call the gate should have stopped before: {words}")
        return call, calls

    def in_process(self, teach_back=None):
        def run(root, base, argv):
            code, lines = mk.gate(root, argv[argv.index("--base") + 1], argv[argv.index("--head") + 1],
                                  publishing="--publishing" in argv, ready="--ready" in argv, teach_back=teach_back)
            return code, "\n".join(lines)
        return run


class PersonGateTests(Policy):
    """No entry: the repository reads as person."""

    def test_ready_refuses_with_no_teach_back_mark_and_names_the_person_s_command(self):
        code, lines = self.gate(ready=True)
        self.assertEqual(code, 1, lines)
        text = "\n".join(lines)
        self.assertIn("merge policy is person", text)
        self.assertIn("it reads none: no teach-back mark is at", text)
        self.assertIn("a person runs `python3 ws.py teach-back`", text)
        self.assertIn("reads reviewed", text)        # the review gate's own answer is still given

    def test_ready_passes_with_a_passed_teach_back_mark(self):
        code, lines = self.gate(ready=True, teach_back=passed)
        self.assertEqual(code, 0, lines)

    def test_a_teach_back_that_did_not_pass_refuses(self):
        code, lines = self.gate(ready=True, teach_back=lambda repo, head, base: ("skipped", "skipped, as a test says"))
        self.assertEqual(code, 1, lines)
        self.assertIn("skipped, as a test says", "\n".join(lines))

    def test_a_passed_teach_back_does_not_stand_in_for_the_review_mark(self):
        self.commit("wslib/extra.py", "X = 9\n")
        code, lines = self.gate(ready=True, teach_back=passed)
        self.assertEqual(code, 1, lines)
        self.assertIn("reads delta", "\n".join(lines))

    def test_a_range_of_pages_alone_still_needs_the_teach_back(self):
        self.git("checkout", "-q", "-b", "pages", "main")
        self.commit("docs/playbooks/a.md", "# A\n\nMore.\n")
        code, lines = self.gate(ready=True)
        self.assertEqual(code, 1, lines)
        self.assertIn("teach-back", "\n".join(lines))
        self.assertEqual(self.gate(ready=True, teach_back=passed)[0], 0)

    def test_a_merge_needs_no_teach_back(self):
        code, lines = self.gate()
        self.assertEqual(code, 0, lines)

    def test_the_policy_is_the_base_s_not_the_head_s(self):
        self.set_policy({"github.com/o/r": "agent"}, branch="work")
        code, lines = self.gate(ready=True)
        self.assertEqual(code, 1, lines)
        self.assertIn("teach-back", "\n".join(lines))


class TeachBackGateTests(Policy):
    """The gate reads the mark a person's `ws.py teach-back` wrote, for the change from the pull request's base."""

    def teach(self, **kw):
        tool = Grader(tempfile.mkdtemp(dir=self.scratch), self.home, COVERED)
        lines = ["It adds.", "."]
        code = teachback.run(self.root, ask=lambda prompt="": lines.pop(0), adapter=tool, out=quiet, **kw)
        self.assertEqual(code, 0)
        self.records("docs: the teach-back")

    def test_a_passed_mark_at_the_head_publishes(self):
        self.teach()
        code, lines = self.gate(ready=True)
        self.assertEqual(code, 0, lines)

    def test_a_skip_does_not_publish(self):
        self.teach(skip=True)
        code, lines = self.gate(ready=True)
        self.assertEqual(code, 1, lines)
        self.assertIn("it reads skipped", "\n".join(lines))

    def test_a_commit_on_a_local_main_the_base_does_not_hold_is_not_taken_for_main_s(self):
        self.teach()
        base = self.git("rev-parse", "main").strip()
        self.git("checkout", "-q", "main")
        self.commit("docs/playbooks/b.md", "# B\n\nNobody explained this.\n")
        self.git("checkout", "-q", "work")
        self.git("merge", "-q", "--no-edit", "main")
        self.assertEqual(teachback.read(self.root, "HEAD")[0], "passed")       # by the local main
        code, lines = mk.gate(self.root, base, "HEAD", publishing=True, ready=True)
        self.assertEqual(code, 1, lines)
        self.assertIn("it reads none", "\n".join(lines))


class AgentGateTests(Policy):
    POLICY = {"github.com/o/r": "agent"}

    def test_ready_needs_no_teach_back(self):
        code, lines = self.gate(ready=True)
        self.assertEqual(code, 0, lines)

    def test_an_agent_entry_counts_only_for_a_repository_the_base_s_list_names(self):
        self.git("checkout", "-q", "main")
        self.write("outward-repos.json", json.dumps({"repositories": []}))
        self.git("add", "--", "outward-repos.json")
        self.git("commit", "-q", "-m", "an empty list")
        self.git("checkout", "-q", "work")
        code, lines = self.gate(ready=True)
        self.assertEqual(code, 1, lines)
        self.assertIn("outward-write list does not name it", "\n".join(lines))

    def test_another_repository_s_agent_entry_does_not_count(self):
        self.git("remote", "set-url", "origin", "git@github.com:o/other.git")
        self.assertEqual(self.gate(ready=True)[0], 1)


class ReadyAndMergeTests(Policy):
    """`ws.py ready` asks the base's engine for the teach-back; `ws.py merge` asks the caller to be a person."""

    def test_ready_asks_the_base_s_engine_for_the_teach_back(self):
        seen = []

        def run(root, base, argv):
            seen.append(argv)
            return self.in_process()(root, base, argv)
        call, calls = self.gh(True)
        said = []
        code = merge.ready(self.root, 5, call=call, say=said.append,
                           gate=lambda root, base, head, **kw: merge.review_gate(root, base, head, run=run, **kw))
        self.assertEqual(code, 1, said)
        self.assertIn("--ready", seen[0])
        self.assertIn("teach-back", "\n".join(said))
        self.assertFalse(any(c[:3] == ["gh", "pr", "ready"] for c in calls))
        call, calls = self.gh(True)
        code = merge.ready(self.root, 5, call=call, say=said.append,
                           gate=lambda root, base, head, **kw: merge.review_gate(
                               root, base, head, run=self.in_process(passed), **kw))
        self.assertEqual(code, 0, said)
        self.assertTrue(any(c[:3] == ["gh", "pr", "ready"] for c in calls))

    def test_a_base_engine_with_no_merge_policy_says_a_person_publishes(self):
        usage = "usage: ws.py [-h] [--root ROOT]\nws.py: error: unrecognized arguments: --ready"
        refused = merge.review_gate(self.root, self.base, self.tip, ready=True, run=lambda root, base, argv: (2, usage))
        self.assertEqual(len(refused), 1)
        self.assertIn("no merge policy", refused[0])
        self.assertIn("a person publishes", refused[0])

    def test_an_agent_s_merge_is_refused_before_the_base_s_engine_runs(self):
        ran = []

        def run(root, base, argv):
            ran.append(argv)
            return 0, ""
        for stdin, environ in ((Terminal(), {"CLAUDECODE": "1"}), (io.StringIO(), {})):
            refused = merge.review_gate(self.root, self.git("rev-parse", "main").strip(), self.head(), merging=True,
                                        run=run, stdin=stdin, environ=environ)
            self.assertEqual(len(refused), 1, refused)
            self.assertIn("merge policy is person", refused[0])
            self.assertIn("from a terminal", refused[0])
        self.assertEqual(ran, [])

    def test_a_person_s_merge_from_a_terminal_goes_on_to_the_gate(self):
        refused = merge.review_gate(self.root, self.git("rev-parse", "main").strip(), self.head(), merging=True,
                                    run=self.in_process(), stdin=Terminal(), environ={})
        self.assertEqual(refused, [])

    def test_a_base_this_clone_does_not_hold_asks_for_a_fetch_not_a_person(self):
        refused = merge.review_gate(self.root, "1" * 40, self.head(), merging=True, run=self.in_process(),
                                    stdin=io.StringIO(), environ={"CLAUDECODE": "1"})
        self.assertEqual(len(refused), 1, refused)
        self.assertIn("does not hold the base", refused[0])
        self.assertIn("git fetch origin", refused[0])

    def test_merge_asks_for_a_person(self):
        call, calls = self.gh(False)
        said = []
        code = merge.merge(self.root, 5, call=call, say=said.append,
                           gate=lambda root, base, head, **kw: merge.review_gate(
                               root, base, head, run=self.in_process(), stdin=io.StringIO(), **dict(kw, environ={})))
        self.assertEqual(code, 1, said)
        self.assertIn("merge policy is person", "\n".join(said))

    def test_merge_gives_its_environment_to_the_gate_and_the_origin_read(self):
        """The caller's environment marks an agent's session, this process's own does not, and standard input is a
        terminal, so only the environment `merge` is given can refuse."""
        call, calls = self.gh(False)
        said, seen, origin = [], [], merge.origin
        given = dict(os.environ, CLAUDECODE="1")

        def read(root, environ=None):
            seen.append(environ)
            return origin(root, environ)
        with mock.patch.dict(os.environ), mock.patch.object(merge, "origin", read):
            for name in reviews.AGENT_MARKERS:
                os.environ.pop(name, None)
            code = merge.merge(self.root, 5, call=call, say=said.append, environ=given,
                               gate=lambda root, base, head, **kw: merge.review_gate(
                                   root, base, head, run=self.in_process(), stdin=Terminal(), **kw))
        self.assertEqual(code, 1, said)
        self.assertIn("CLAUDECODE is set", "\n".join(said))
        self.assertTrue(seen and all(environ is given for environ in seen))


class OtherBase(Policy):
    """A pull request based on `side`, a branch an agent can write, whose manifest names the repository agent."""

    def setUp(self):
        super().setUp()
        self.git("branch", "side", "main")
        if self.POLICY is None:
            self.set_policy({"github.com/o/r": "agent"}, branch="side")

    def publish_from(self, base, **kw):
        call, calls = self.gh(True, base=base, **kw)
        said, ran = [], []

        def run(root, base, argv):
            ran.append(argv)
            return self.in_process()(root, base, argv)
        code = merge.ready(self.root, 5, call=call, say=said.append,
                           gate=lambda root, base, head, **kw: merge.review_gate(root, base, head, run=run, **kw))
        self.assertEqual(code == 0, any(c[:3] == ["gh", "pr", "ready"] for c in calls))
        return code, "\n".join(said), ran


class PersonOtherBaseTests(OtherBase):
    """Row 73 of the review of 335c599 on m4/l6: main reads person, so `ws.py ready` publishes into main alone."""

    def test_the_gate_alone_would_take_the_policy_from_the_other_branch(self):
        self.assertEqual(mk.gate(self.root, "side", "HEAD", publishing=True, ready=True)[0], 0)

    def test_ready_refuses_another_base_before_that_branch_s_engine_runs(self):
        code, said, ran = self.publish_from("side")
        self.assertEqual(code, 1, said)
        self.assertIn("based on side, not on main", said)
        self.assertIn("merge policy at main is person", said)
        self.assertEqual(ran, [])

    def test_a_default_branch_commit_this_clone_does_not_hold_asks_for_a_fetch(self):
        code, said, ran = self.publish_from("side", tip="1" * 40)
        self.assertEqual(code, 1, said)
        self.assertIn("git fetch origin", said)
        self.assertEqual(ran, [])

    def test_the_policy_is_read_at_github_s_commit_not_at_this_clone_s_main(self):
        there = self.git("rev-parse", "main").strip()
        self.set_policy({"github.com/o/r": "agent"})
        code, said, ran = self.publish_from("side", tip=there)
        self.assertEqual(code, 1, said)
        self.assertIn("merge policy at main is person", said)
        self.assertEqual(ran, [])

    def test_a_base_that_moves_between_gh_s_two_answers_publishes_nothing(self):
        call, calls = self.gh(True, moved="side")
        with self.assertRaises(merge.MergeError) as caught:
            merge.ready(self.root, 5, call=call, say=quiet, gate=lambda *a, **kw: [])
        self.assertIn("a base other than main", str(caught.exception))
        self.assertFalse(any(c[:3] == ["gh", "pr", "ready"] for c in calls))

    def test_an_answer_that_names_no_default_branch_or_no_commit_publishes_nothing(self):
        for place, answer in (("repos/o/r", {}), ("repos/o/r", []), ("repos/o/r/branches/main", {"name": "main"}),
                              ("repos/o/r/branches/main", {"commit": {"sha": "main"}})):
            with self.subTest(place=place, answer=answer):
                call, calls = self.gh(True, base="side")

                def changed(words):
                    return (0, json.dumps(answer), "") if words[-1] == place else call(words)
                with self.assertRaises(merge.MergeError):
                    merge.ready(self.root, 5, call=changed, say=quiet, gate=lambda *a, **kw: [])
                self.assertFalse(any(c[:3] == ["gh", "pr", "ready"] for c in calls))


class AgentOtherBaseTests(OtherBase):
    POLICY = {"github.com/o/r": "agent"}

    def test_ready_still_publishes_a_stacked_pull_request(self):
        code, said, ran = self.publish_from("side")
        self.assertEqual(code, 0, said)
        self.assertEqual(len(ran), 1)


class HookTests(unittest.TestCase):
    """What the `review_gate` hook says when it refuses; its cases hold only whether it does."""

    def refusal(self, command, tops=("/w",)):
        return review_gate.decide({"command": command, "cwd": "/w", "worktrees": {"tops": list(tops), "cwd": "/w"},
                                   "repositories": {"repositories": LISTED}, "origin": "github.com/o/r"},
                                  {"merge_policy": {"github.com/o/r": "person"}})

    def test_no_working_copy_listed_says_git_could_not_list_them(self):
        self.assertIn("git could not list", self.refusal("python3 ws.py merge 5", tops=()))
        self.assertNotIn("git could not list", self.refusal("python3 /elsewhere/ws.py merge 5"))

    def test_each_refusal_reads_as_a_sentence(self):
        for command, what in (("ws.py merge 5", "an agent's ws.py merge is refused"),
                              ('ws.py "$C" 5', "an agent's ws.py command whose word is computed when it runs, and so "
                                               "may be merge, is refused")):
            for text in (self.refusal(f"python3 {command}"), self.refusal(f"python3 {command}", tops=()),
                         self.refusal(f"python3 /elsewhere/{command}")):
                with self.subTest(text=text):
                    self.assertIn(what, text)


class MergePolicyAtTests(Policy):
    """wslib/merge.py's `merge_policy`: the policy at a commit, from its manifest and the list it tracks."""

    POLICY = {"github.com/o/r": "agent"}

    def commit_main(self, files):
        self.git("checkout", "-q", "main")
        for name, data in files.items():
            self.write(name, json.dumps(data))
        self.git("add", "--", *files)
        self.git("commit", "-q", "-m", "a test's base")
        self.git("checkout", "-q", "work")
        return self.git("rev-parse", "main").strip()

    def test_this_fixture_reads_as_agent(self):
        self.assertEqual(merge.merge_policy(self.root, "main")[0], "agent")

    def test_a_manifest_that_cannot_be_read_reads_as_person(self):
        good = json.loads(self.git("show", "main:workspace.json"))
        broken = [["x"], dict(good, parts=None), dict(good, parts=5), dict(good, parts=good["parts"] + ["x"])]
        for found in [merge.merge_policy(self.root, "1" * 40)] + [
                merge.merge_policy(self.root, "main", manifest=manifest) for manifest in broken]:
            self.assertEqual(found[0], "person")
            self.assertIn("cannot be read", found[1])

    def test_the_list_the_outward_write_entry_names_is_the_one_read(self):
        manifest = json.loads(self.git("show", "main:workspace.json"))
        manifest["parts"].append({"use": "outward_write", "why": "a test", "list": "elsewhere.json"})
        base = self.commit_main({"workspace.json": manifest, "outward-repos.json": {"repositories": []},
                                 "elsewhere.json": {"repositories": ["github.com/o/r"]}})
        self.assertEqual(merge.merge_policy(self.root, base)[0], "agent")
        base = self.commit_main({"elsewhere.json": {"repositories": ["github.com/o/r2"]}})
        self.assertEqual(merge.merge_policy(self.root, base)[0], "person")

    def test_a_list_that_is_not_text_lists_nothing_rather_than_the_default_list(self):
        manifest = json.loads(self.git("show", "main:workspace.json"))
        self.assertEqual(merge.merge_policy(self.root, "main", manifest=manifest)[0], "agent")
        manifest["parts"].append({"use": "outward_write", "why": "a test", "list": 5})
        self.assertEqual(merge.merge_policy(self.root, "main", manifest=manifest)[0], "person")

    def test_a_list_entry_not_in_the_list_s_form_empties_the_list_as_the_runner_reads_it(self):
        base = self.commit_main({"outward-repos.json": {"repositories": ["github.com/o/r", "github.com"]}})
        self.assertEqual(merge.merge_policy(self.root, base)[0], "person")

    def test_the_hook_and_the_command_read_different_lists_and_the_command_fails_closed(self):
        """The hook's `repositories` fact adds the list kept outside the repository; the command reads the tracked list
        at the base alone. A repository named `agent` and listed only outside the repository passes the hook, and
        `ws.py merge` then reads it as person (decision 0023, "The policy never widens where agents may write")."""
        base = self.commit_main({"outward-repos.json": {"repositories": []}})
        self.write("outward-repos.json", json.dumps({"repositories": []}))
        private = self.root.parent / "kept-outside.json"
        self.addCleanup(lambda: private.unlink() if private.exists() else None)
        cwd, config = self.root.as_posix(), {"merge_policy": self.POLICY}

        def hook():
            event = runner.shell_event(self.root, {"command": "python3 ws.py merge 5", "cwd": cwd},
                                       [partlib.Part("review_gate", review_gate, [], config)], None, cwd)
            return review_gate.decide(event, config)
        with mock.patch.dict(os.environ, {"WS_OUTWARD_LIST": str(private)}):
            self.assertIn("list does not name it", hook())
            private.write_text(json.dumps({"repositories": ["github.com/o/r"]}), encoding="utf-8")
            self.assertIsNone(hook())
            self.assertEqual(merge.merge_policy(self.root, base)[0], "person")


class AgentReadyAndMergeTests(Policy):
    POLICY = {"github.com/o/r": "agent"}

    def test_ready_needs_no_teach_back(self):
        call, calls = self.gh(True)
        said = []
        code = merge.ready(self.root, 5, call=call, say=said.append,
                           gate=lambda root, base, head, **kw: merge.review_gate(
                               root, base, head, run=self.in_process(), **kw))
        self.assertEqual(code, 0, said)

    def test_an_agent_s_merge_goes_on_to_the_gate(self):
        refused = merge.review_gate(self.root, self.git("rev-parse", "main").strip(), self.head(), merging=True,
                                    run=self.in_process(), stdin=io.StringIO(), environ={"CLAUDECODE": "1"})
        self.assertEqual(refused, [])


if __name__ == "__main__":
    unittest.main()
