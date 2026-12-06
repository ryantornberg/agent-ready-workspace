"""M4 slice L6: the merge policy. Criterion 44, and criterion 45's unit half.

The policy is read from the `review_gate` part's manifest entry (wslib/policy.py). In a `person` repository,
`ws.py ready` publishes only with a passed teach-back mark at the head, which the base's engine reads
(wslib/mark.py, `gate` with `ready`), and `ws.py merge` refuses a caller that is not a person at a terminal. Slice L5
writes the teach-back mark; until it lands no mark is read, so the tests that show a publish with one give the gate a
stand-in. The hook's half is in parts/review_gate.cases.json, and the recorded run is tests/test_review_gate_run.py's.

Run: python3 -m unittest tests.test_merge_policy -b
"""
import io
import json
import os
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from wslib import mark as mk  # noqa: E402
from wslib import merge  # noqa: E402
from wslib import policy  # noqa: E402
from wslib import shellfacts  # noqa: E402
from tests.test_review_mark import Marked, quiet  # noqa: E402

THIS = "github.com/ryantornberg/agent-ready-workspace"
LISTED = [policy.place("github.com/o/r")]


def places(*names):
    return [policy.place(name) for name in names]


class Terminal(io.StringIO):
    def isatty(self):
        return True


def passed(repo, head):
    """A stand-in for a passed teach-back mark at the head, which slice L5's `ws.py teach-back` will write."""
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

    def test_the_entry_is_the_review_gate_part_s(self):
        manifest = {"parts": [{"use": "links"}, {"use": "review_gate", "merge_policy": {"github.com/o/r": "agent"}}]}
        self.assertEqual(policy.entries(manifest), {"github.com/o/r": "agent"})
        self.assertEqual(policy.entries({"parts": [{"use": "review_gate"}]}), {})
        self.assertEqual(policy.entries({}), {})


class ThisRepositoryTests(unittest.TestCase):
    """Criterion 44, in this repository: the tests stay in the kit, so an instance's list is not held to it."""

    def setUp(self):
        self.manifest = json.loads((ROOT / "workspace.json").read_text(encoding="utf-8"))
        self.found = policy.entries(self.manifest)
        self.listed = json.loads((ROOT / "outward-repos.json").read_text(encoding="utf-8"))["repositories"]

    def test_every_repository_the_tracked_list_names_has_an_entry(self):
        for repository in self.listed:
            with self.subTest(repository):
                self.assertIn(policy._key(repository), {policy._key(name) for name in self.found})

    def test_every_entry_names_a_repository_of_the_tracked_list_so_none_comes_from_the_private_one(self):
        listed = {policy._key(name) for name in self.listed}
        for name, value in self.found.items():
            with self.subTest(name):
                self.assertIn(policy._key(name), listed)
                self.assertIn(value, policy.POLICIES)

    def test_no_entry_names_a_repository_of_the_list_kept_outside_the_repository(self):
        private = shellfacts.private_list()
        if not os.path.isfile(private):
            self.skipTest(f"no list at {private} on this machine")
        names = json.loads(pathlib.Path(private).read_text(encoding="utf-8-sig")).get("repositories") or []
        kept = {policy._key(name) for name in names}
        self.assertFalse(kept & {policy._key(name) for name in self.found})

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

    def gh(self, draft):
        head = self.head()
        view = {"number": 5, "state": "OPEN", "isDraft": draft, "baseRefName": "main", "headRefName": "work",
                "headRefOid": head, "isCrossRepository": False, "url": "u"}
        oids = {"baseRefOid": self.git("rev-parse", "main").strip(), "headRefOid": head}
        calls = []

        def call(words):
            calls.append(list(words))
            if words[:3] == ["gh", "pr", "view"] and "baseRefOid,headRefOid" in words:
                return 0, json.dumps(oids), ""
            if words[:3] == ["gh", "pr", "view"]:
                return 0, json.dumps(view), ""
            if words[:3] == ["gh", "pr", "ready"]:
                return 0, "", ""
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

    def test_ready_refuses_with_no_teach_back_mark_and_names_slice_l5(self):
        code, lines = self.gate(ready=True)
        self.assertEqual(code, 1, lines)
        text = "\n".join(lines)
        self.assertIn("merge policy is person", text)
        self.assertIn("teach-back", text)
        self.assertIn("slice L5", text)
        self.assertIn("reads reviewed", text)        # the review gate's own answer is still given

    def test_ready_passes_with_a_passed_teach_back_mark(self):
        code, lines = self.gate(ready=True, teach_back=passed)
        self.assertEqual(code, 0, lines)

    def test_a_teach_back_that_did_not_pass_refuses(self):
        code, lines = self.gate(ready=True, teach_back=lambda repo, head: ("skipped", "skipped, as a test says"))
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

    def test_merge_asks_for_a_person(self):
        call, calls = self.gh(False)
        said = []
        code = merge.merge(self.root, 5, call=call, say=said.append,
                           gate=lambda root, base, head, **kw: merge.review_gate(
                               root, base, head, run=self.in_process(), stdin=io.StringIO(), environ={}, **kw))
        self.assertEqual(code, 1, said)
        self.assertIn("merge policy is person", "\n".join(said))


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
