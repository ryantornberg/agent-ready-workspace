"""M4 slice L3: the review mark, `review status` and the review gate's checks. Criteria 37, 39 and 40's unit half.

Each test builds a throwaway workspace with a bare remote, reviews its tip with the recorded transcripts L2's tests
use (tests/test_review_collect.py), commits and pushes the records, and marks the reviewed commit with
`wslib/mark.py`. No agent runs here. The recorded runs of criteria 38 and 40 are tests/test_review_gate_run.py's.

Run: python3 -m unittest tests.test_review_mark -b
"""
import json
import pathlib
import subprocess
import sys
import unittest
import unittest.mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from wslib import collect as c  # noqa: E402
from wslib import dispatch as d  # noqa: E402
from wslib import mark as mk  # noqa: E402
from wslib import merge  # noqa: E402
from tests.test_review_collect import NONE, REPLY, Collecting  # noqa: E402

TWO = ("| # | Severity | Kind | Where | Finding | Evidence |\n|---|---|---|---|---|---|\n"
       "| 1 | should-fix | obvious-fix | calc.py:2 | add has no test | read calc.py, verified |\n"
       "| 2 | blocker | obvious-fix | calc.py:2 | add is wrong and untested | read calc.py, verified |\n\n"
       "Findings: 2\nDimension complete: {dimension}")
SECURITY = ("| # | Severity | Kind | Where | Finding | Evidence |\n|---|---|---|---|---|---|\n"
            "| 1 | should-fix | decision | wslib/extra.py:1 | X is read from the environment | read it, verified |\n\n"
            "Findings: 1\nDimension complete: {dimension}")


def quiet(*_):
    pass


class _Terminal:
    """Standard input as a person's terminal gives it."""

    def isatty(self):
        return True


TERMINAL = _Terminal()


class Marked(Collecting):
    """A workspace on `work` whose range changes a machinery path, with a bare `origin` holding main and work."""

    def setUp(self):
        super().setUp()
        self.commit("wslib/extra.py", "X = 1\n")
        self.tip = self.head()
        self.origin = self.scratch / "origin.git"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(self.origin)], check=True, capture_output=True)
        self.git("remote", "add", "origin", str(self.origin))
        self.git("push", "-q", "origin", "main")
        self.git("push", "-q", "-u", "origin", "work")

    def records(self, message="docs: the review's records"):
        self.git("add", "--", "docs/records/reviews")
        self.git("commit", "-q", "-m", message)

    def push(self):
        self.git("push", "-q", "origin", "HEAD:work")

    def review(self, reply=NONE, label="code", values=None):
        """One code session at the tip, which is also the whole-branch pass; collect; commit and push the records."""
        self.session(label, values=values, reply=reply)
        completion = self.collect()
        self.findings_file = self.root / completion["findings_record"]
        return completion

    def settle(self, number, disposition, path=None):
        path = path or self.findings_file
        lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
        index = next(i for i, line in enumerate(lines) if line.startswith(f"| {number} |"))
        cells = c.cells(lines[index])
        cells[7] = disposition
        lines[index] = "| " + " | ".join(cells) + " |\n"
        path.write_text("".join(lines), encoding="utf-8")

    def publish(self):
        self.records()
        self.push()

    def mark(self, **kw):
        return mk.write(self.root, out=quiet, **kw)

    def refused(self, *texts):
        with self.assertRaises(mk.MarkError) as caught:
            self.mark()
        for text in texts:
            self.assertIn(text, str(caught.exception))
        return str(caught.exception)

    def marked(self, reply=NONE):
        """A review with no open blocker, marked, and the mark committed and pushed."""
        self.review(reply)
        self.publish()
        mark = self.mark()
        self.git("add", "--", mk.mark_path("work", mark["tip"]))
        self.git("commit", "-q", "-m", "docs: the review mark")
        self.push()
        return mark

    def status(self, tip="HEAD", committed=False):
        source = mk.Source(self.root, self.head() if committed else None)
        return mk.status(self.root, tip, source)


class MarkRefusalTests(Marked):
    """Criterion 37: `ws.py review mark` refuses in each case L3 lists."""

    def test_a_complete_review_with_nothing_open_is_marked(self):
        self.review(REPLY)
        self.publish()
        mark = self.mark()
        self.assertEqual(mark["tip"], self.tip)
        self.assertEqual(mark["fingerprint"], mk.fingerprint(self.root, self.base, self.tip))
        path = self.root / mk.mark_path("work", self.tip)
        self.assertTrue(path.is_file())
        self.assertIn("unsigned", json.loads(path.read_text(encoding="utf-8"))["basis"])

    def test_a_tree_with_a_change_beside_the_records_is_refused(self):
        self.review()
        self.publish()
        self.write("wslib/extra.py", "X = 2\n")
        self.refused("the tree is not clean but for the record paths: wslib/extra.py")

    def test_an_uncommitted_record_is_no_refusal(self):
        self.review()
        self.publish()
        self.write("docs/records/note.md", "a record\n")
        self.mark()

    def test_a_branch_origin_does_not_hold_is_refused(self):
        self.git("push", "-q", "origin", "--delete", "work")
        self.review()
        self.records()
        self.refused("origin holds no branch work")

    def test_a_code_commit_on_origin_after_the_reviewed_one_is_refused(self):
        self.review()
        self.records()
        self.commit("wslib/extra.py", "X = 3\n")
        self.push()
        with self.assertRaises(mk.MarkError) as caught:
            self.mark(tip=self.tip)
        self.assertIn("not record-only", str(caught.exception))
        self.assertIn("changes wslib/extra.py", str(caught.exception))
        self.assertIn("has a completion record", self.refused())

    def test_no_findings_record_for_the_reviewed_commit_is_refused(self):
        self.review()
        self.findings_file.unlink()
        self.publish()
        self.refused("no findings record names the reviewed commit")

    def test_an_incomplete_review_is_refused(self):
        self.session(values=self.values(base=self.tip))      # code over nothing: no whole-branch pass
        self.collect()
        self.publish()
        self.refused("the completion record is not complete", "the review has no whole-branch pass")

    def test_an_open_blocker_from_this_round_is_refused(self):
        self.review(REPLY.replace("should-fix", "blocker"))
        self.publish()
        self.refused("row 1 is open at a blocking severity")

    def test_a_blocker_this_round_reported_passes_only_declined_with_a_key_or_an_acceptance(self):
        self.review(REPLY.replace("should-fix", "blocker"))
        cases = [("open", False), ("deferred to the defect register", False),
                 ("declined: not a fault here", False),
                 ('declined: SEC-12 says "the sum is defined this way by the spec"', False),       # no home (Q133)
                 ('declined: calc.py holds it; SEC-12 says "the sum is defined this way by the spec"', True),
                 ("declined: calc.py defines it so; accepted by RT 2026-11-30", True)]
        for disposition, passes in cases:
            with self.subTest(disposition):
                self.settle(1, disposition)
                self.git("add", "--", "docs/records/reviews")
                self.git("commit", "-q", "--allow-empty", "-m", "docs: settle")
                self.push()
                if passes:
                    self.mark()
                else:
                    self.refused("row 1 ")

    def test_a_should_fix_declined_at_its_round_is_marked(self):
        self.review(REPLY)
        self.settle(1, "declined: calc.py defines the sum this way, as the spec asks")
        self.publish()
        self.mark()

    def test_a_deleted_row_is_caught(self):
        self.review(REPLY)
        text = self.findings_file.read_text(encoding="utf-8")
        self.findings_file.write_text("".join(line for line in text.splitlines(keepends=True)
                                              if not line.startswith("| 1 |")), encoding="utf-8")
        self.publish()
        self.refused("row 1, which the collector wrote, is missing from the findings record")

    def test_a_row_edited_beyond_its_disposition_is_caught(self):
        self.review(REPLY.replace("should-fix", "blocker"))
        text = self.findings_file.read_text(encoding="utf-8")
        self.findings_file.write_text(text.replace("| blocker |", "| nit |"), encoding="utf-8")
        self.publish()
        self.refused("row 1 of the findings record differs from what the collector wrote")

    def test_a_row_the_collector_did_not_write_is_caught(self):
        self.review(REPLY)
        with self.findings_file.open("a", encoding="utf-8") as handle:
            handle.write("| 2 | code | nit | obvious-fix | a | b | c | open |\n")
        self.publish()
        self.refused("row 2 of the findings record was not written by the collector")

    def test_a_completion_record_with_no_row_fingerprints_is_refused(self):
        completion = self.review(REPLY)
        path = c.completion_path(self.root, "work", self.tip)
        data = json.loads(path.read_text(encoding="utf-8"))
        del data["rows"]
        path.write_text(json.dumps(data), encoding="utf-8")
        self.publish()
        self.refused("holds no row fingerprints")
        self.assertTrue(completion["complete"])

    def test_a_declined_security_finding_needs_a_key_with_its_quote_or_an_acceptance(self):
        self.review(SECURITY, label="security", values=self.values("security"))
        self.session(values=self.values(), reply=NONE)        # the whole-branch pass
        self.collect()
        cases = [
            ("declined: not a risk here", False, "neither a tracker key nor an acceptance"),
            ("declined: tracked as SEC-12", False, "shows by no quote and no comment id"),
            ('declined: SEC-12 says "the variable is read once at start and never logged"', True, None),
            ("declined: SEC-12, comment 4471", True, None),
            ("declined: accepted by RT 2026-11-30", True, None),
            ("declined: accepted by RT 2026-13-30", False, "is not a date"),
        ]
        for disposition, passes, text in cases:
            with self.subTest(disposition):
                row = ["1", "security", "should-fix", "decision", "a", "b", "c", disposition]
                why = mk.declined_without_basis(row)
                self.assertEqual(why is None, passes, why)
                if text:
                    self.assertIn(text, why)
        self.settle(1, "declined: not a risk here")
        self.publish()
        self.refused("row 1 is a declined security finding with neither a tracker key nor an acceptance")

    def test_a_second_dispatch_of_one_dimension_at_the_tip_after_collect_is_refused(self):
        self.review()
        self.session("code", attempt=2, reply=REPLY.replace("should-fix", "blocker"))
        self.publish()
        self.refused("was not collected")

    def test_a_round_at_an_earlier_tip_left_uncollected_is_refused(self):
        earlier = self.git("rev-parse", "HEAD~1").strip()
        self.session(values=self.values(base=self.base, tip=earlier), record_tip=earlier)
        self.review()
        self.publish()
        self.refused("was not collected", f"--tip {earlier[:12]}")

    def test_a_dispatch_still_running_is_refused(self):
        self.review()
        record = self.session("security", values=self.values("security"), outcome="running")
        record.update(outcome="running", started=d._now(), owner={"pid": __import__("os").getpid(), "host": d._host()})
        d._write(self.root, record)
        self.publish()
        self.refused("is still running")

    def test_a_row_marked_fixed_at_the_tip_without_a_re_check_is_refused(self):
        self.review(REPLY)
        self.settle(1, "fixed: tests.test_calc")
        self.publish()
        self.refused("row 1 is marked 'fixed: tests.test_calc' and no re-check confirmed it")

    def test_it_reads_the_collector_s_open_blocking_rows(self):
        self.review(REPLY.replace("should-fix", "blocker"))
        path = c.completion_path(self.root, "work", self.tip)
        self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["open_blocking_rows"], [1])
        self.publish()
        with unittest.mock.patch.object(c, "open_blocking", return_value=[]):
            self.refused("row 1 is open at a blocking severity")


class StricterDuplicateTests(Marked):
    """L2's defect, closed: a duplicate counts at the stricter of the two rows' severities, through a reopen too."""

    def test_a_blocker_marked_duplicate_of_a_lower_row_stays_blocking_after_a_reopen(self):
        self.review(TWO)
        earlier, first = self.findings_file, self.tip
        self.settle(1, "fixed: tests.test_calc")
        self.settle(2, "duplicate of row 1")
        self.commit("wslib/extra.py", "X = 4\n")
        self.tip = self.head()
        self.session(values=self.values(base=first))
        self.session("whole-branch", values=self.values(), whole_branch=True)
        rows = d._rows(self.root, f"{earlier.relative_to(self.root).as_posix()}#review-of-{first}:1", "rows")
        self.session("re-check", "review-recheck", reply="row 1 | reopened | no test guards it, verified\nRe-check complete",
                     values={"rows": rows, "base commit": first, "tip commit": self.tip, "tier": "driver"})
        completion = self.collect()
        self.assertEqual(completion["rechecked"][0]["new_row"], 3)
        self.assertEqual(completion["open_blocking_rows"], [3])
        self.findings_file = self.root / completion["findings_record"]
        self.publish()
        self.refused("row 3 is open at a blocking severity")
        chain = c.carried(self.root, self.findings_file)
        self.assertEqual([info["path"] for info in chain], [self.findings_file, earlier])
        self.assertEqual(c.reopened_as(self.root, chain), [(1, 3)])
        lines = []
        c.report(completion, out=lines.append, root=self.root)
        self.assertTrue(any(line.startswith("  row 3, ") and "counted as blocker" in line for line in lines), lines)
        second = self.tip                                 # a third round reopens row 3, by a pair only this round's record holds
        self.settle(3, "fixed: tests.test_calc")
        self.commit("wslib/extra.py", "X = 5\n")
        self.tip = self.head()
        self.session("code 3", values=self.values(base=second))
        self.session("whole-branch 3", values=self.values(), whole_branch=True)
        rows = d._rows(self.root, f"{self.findings_file.relative_to(self.root).as_posix()}#review-of-{second}:3", "rows")
        self.session("re-check 3", "review-recheck", reply="row 3 | reopened | no test guards it, verified\nRe-check complete",
                     values={"rows": rows, "base commit": second, "tip commit": self.tip, "tier": "driver"})
        completion, lines = self.collect(), []
        new = completion["rechecked"][0]["new_row"]
        c.report(completion, out=lines.append, root=self.root)
        self.assertTrue(any(line.startswith(f"  row {new}, ") and "counted as blocker" in line for line in lines), lines)

    def test_grades_follow_a_duplicate_chain_and_a_reopen(self):
        rows = [["1", "code", "nit", "k", "a", "b", "c", "fixed"],
                ["2", "code", "should-fix", "k", "a", "b", "c", "duplicate of row 1"],
                ["3", "code", "blocker", "k", "a", "b", "c", "duplicate of row 2"],
                ["4", "code, reopened", "nit", "k", "a", "b", "c", "open"]]
        self.assertEqual(c.grades(rows, [(1, 4)]), {"1": 2, "2": 1, "3": 2, "4": 2})
        self.assertEqual(c.open_blocking(rows, (), [(1, 4)]), [4])
        self.assertEqual(c.open_blocking(rows, (), []), [])
        self.assertEqual(c.grades([["1", "x", "unknown", "k", "a", "b", "c", "open"]])["1"], 2)


class StatusTests(Marked):
    """Criterion 39: `review status` gives each of its four answers."""

    def test_none_with_no_mark(self):
        self.assertEqual(self.status()["answer"], "none")

    def test_reviewed_at_the_marked_commit_and_after_record_only_commits(self):
        mark = self.marked()
        self.assertEqual(self.status(mark["tip"])["answer"], "reviewed")
        found = self.status()
        self.assertEqual(found["answer"], "reviewed")
        self.assertIn("change only record paths", found["why"])
        self.write("docs/plans/p.md", "# A plan\n")
        self.write("evals/runs/x/record.json", "{}\n")
        self.git("add", "--", "docs/plans/p.md", "evals/runs/x/record.json")
        self.git("commit", "-q", "-m", "docs: a plan and a run record")
        self.assertEqual(self.status()["answer"], "reviewed")

    def test_delta_after_a_commit_that_changes_any_other_path(self):
        self.marked()
        self.commit("docs/playbooks/a.md", "# A, changed\n")
        found = self.status()
        self.assertEqual(found["answer"], "delta")
        self.assertIn("changes docs/playbooks/a.md", found["why"])

    def test_a_clean_merge_from_main_keeps_the_mark_and_a_resolved_conflict_does_not(self):
        self.marked()
        self.git("checkout", "-q", "main")
        self.commit("docs/playbooks/a.md", "# A, as main has it\n")
        self.git("checkout", "-q", "work")
        self.git("merge", "-q", "--no-edit", "main")
        self.assertEqual(self.status()["answer"], "reviewed")
        self.git("checkout", "-q", "main")
        self.commit("wslib/extra.py", "X = 'main'\n")
        self.git("checkout", "-q", "work")
        done = subprocess.run(["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@e.invalid",
                               "merge", "-q", "--no-edit", "main"], capture_output=True, text=True)
        self.assertNotEqual(done.returncode, 0)
        self.write("wslib/extra.py", "X = 1\n")
        self.git("add", "--", "wslib/extra.py")
        self.git("commit", "-q", "--no-edit")
        found = self.status()
        self.assertEqual(found["answer"], "delta")
        self.assertIn("resolves a conflict", found["why"])

    def test_a_mark_reached_only_through_a_second_parent_is_delta(self):
        mark = self.marked()
        self.git("checkout", "-q", "-b", "other", "main")
        self.commit("docs/playbooks/d.md", "# D\n")
        self.git("merge", "-q", "--no-edit", "work")
        found = self.status()
        self.assertEqual(found["answer"], "delta")
        self.assertIn(f"the marked commit {mark['tip'][:12]} is not on the tip's first-parent line", found["why"])

    def test_a_merge_of_a_branch_main_does_not_hold_is_delta(self):
        self.marked()
        self.git("checkout", "-q", "-b", "side", "main")
        self.commit("docs/playbooks/c.md", "# C\n")
        self.git("checkout", "-q", "work")
        self.git("merge", "-q", "--no-edit", "side")
        found = self.status()
        self.assertEqual(found["answer"], "delta")
        self.assertIn("a merge of a commit main does not hold", found["why"])

    def test_a_merge_that_changes_more_than_main_brings_is_delta(self):
        self.marked()
        self.git("checkout", "-q", "main")
        self.commit("docs/playbooks/b.md", "# B\n")
        self.git("checkout", "-q", "work")
        self.git("merge", "-q", "--no-commit", "main")
        self.write("wslib/extra.py", "X = 5\n")
        self.git("add", "--", "wslib/extra.py")
        self.git("commit", "-q", "--no-edit")
        self.assertIn("also changes wslib/extra.py", self.status()["why"])

    def test_rebased_when_another_commit_with_the_same_patch_holds_it_and_a_person_accepts_it(self):
        self.marked()
        self.git("checkout", "-q", "main")
        self.commit("docs/playbooks/b.md", "# B\n")
        self.git("checkout", "-q", "work")
        self.git("rebase", "-q", "main")
        found = self.status()
        self.assertEqual(found["answer"], "rebased")
        self.assertIn("holds a mark with the tip's fingerprint", found["why"])
        self.git("rebase", "-q", "--onto", "main", "HEAD~2", "HEAD")      # the records, dropped
        self.git("checkout", "-q", "-B", "work")
        self.assertEqual(self.status()["answer"], "none")

    def test_a_patch_git_tells_apart_is_not_rebased(self):
        self.write("wslib/two.py", "def f():\n    x = 1\n\n\ndef g():\n    x = 1\n")
        self.git("add", "--", "wslib/two.py")
        self.git("commit", "-q", "-m", "two")
        self.git("push", "-q", "origin", "HEAD:main")
        self.git("checkout", "-q", "-B", "main")
        self.git("checkout", "-q", "-b", "in-f")
        self.write("wslib/two.py", "def f():\n    x = 1\n    return x\n\n\ndef g():\n    x = 1\n")
        self.git("add", "--", "wslib/two.py")
        self.git("commit", "-q", "-m", "return in f")
        self.tip = self.head()
        self.git("push", "-q", "origin", "in-f")
        self.base = self.git("rev-parse", "main").strip()
        self.session(branch="in-f", values=self.values(), reply=NONE)
        self.collect(branch="in-f")
        self.git("add", "--", "docs/records/reviews")
        self.git("commit", "-q", "-m", "records")
        self.git("push", "-q", "origin", "in-f")
        mk.write(self.root, out=quiet)
        self.git("add", "--", "docs/records/reviews")
        self.git("commit", "-q", "-m", "mark")
        self.git("checkout", "-q", "-b", "in-g", "main")
        self.git("checkout", "-q", "in-f", "--", "docs/records/reviews")
        self.write("wslib/two.py", "def f():\n    x = 1\n\n\ndef g():\n    x = 1\n    return x\n")
        self.git("add", "--", "wslib/two.py", "docs/records/reviews")
        self.git("commit", "-q", "-m", "return in g")
        mark = next((self.root / mk.MARKS).glob("in-f/*.json"))
        data = json.loads(mark.read_text(encoding="utf-8"))
        self.assertEqual(data["fingerprint"], mk.fingerprint(self.root, "main", "HEAD"))   # the same lines
        self.assertNotEqual(mk.patch_id(self.root, "main", "HEAD"), mk.patch_id(self.root, data["base"], data["tip"]))
        self.assertEqual(self.status()["answer"], "none")

    def test_accept_turns_rebased_into_reviewed(self):
        self.marked()
        self.git("checkout", "-q", "main")
        self.commit("docs/playbooks/b.md", "# B\n")
        self.git("checkout", "-q", "work")
        self.git("rebase", "-q", "main")
        rebased = self.status()
        mark = mk.accept(self.root, out=quiet, stdin=TERMINAL, environ={})
        self.assertEqual(mark["accepted"]["from"], rebased["path"])
        found = self.status()
        self.assertEqual(found["answer"], "reviewed")
        self.assertIsNotNone(found["mark"]["accepted"])

    def test_accept_refuses_a_tip_that_is_not_rebased(self):
        with self.assertRaises(mk.MarkError) as caught:
            mk.accept(self.root, out=quiet, stdin=TERMINAL, environ={})
        self.assertIn("not rebased", str(caught.exception))

    def test_the_command_prints_the_answer(self):
        self.marked()
        lines = []
        from wslib import review as r
        r.status(self.root, out=lines.append)
        self.assertTrue(lines[0].startswith("Status: reviewed from docs/records/reviews/marks/work/"), lines[0])


class ForgeryTests(Marked):
    """Criterion 38's unit half: a forged mark reads `none`, and says why it does not stand."""

    def forged(self, *texts):
        found = self.status()
        self.assertEqual(found["answer"], "none")
        why = " ".join(w for _, w in found["forged"])
        for text in texts:
            self.assertIn(text, why)

    def test_a_mark_edited_by_hand_reads_none(self):
        mark = self.marked()
        path = self.root / mk.mark_path("work", mark["tip"])
        data = json.loads(path.read_text(encoding="utf-8"))
        data["fingerprint"] = "0" * 64
        path.write_text(json.dumps(data), encoding="utf-8")
        self.forged("edited by hand")

    def test_a_mark_copied_from_another_commit_reads_none(self):
        mark = self.marked()
        self.commit("wslib/extra.py", "X = 6\n")
        source = self.root / mk.mark_path("work", mark["tip"])
        data = json.loads(source.read_text(encoding="utf-8"))
        source.unlink()
        copied = self.root / mk.mark_path("work", self.head())
        copied.write_text(json.dumps(dict(data, tip=self.head())), encoding="utf-8")
        self.forged("completion record")

    def test_a_mark_copied_to_another_path_reads_none(self):
        mark = self.marked()
        source = self.root / mk.mark_path("work", mark["tip"])
        target = self.root / mk.MARKS / "other" / source.name
        target.parent.mkdir(parents=True)
        target.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
        source.unlink()
        self.forged("copied from another commit or branch")

    def test_a_mark_with_no_completion_record_behind_it_reads_none(self):
        mark = self.marked()
        (self.root / mark["completion_record"]).unlink()
        self.forged("no completion record is behind it")

    def test_a_completion_record_edited_after_the_mark_reads_none(self):
        mark = self.marked()
        path = self.root / mark["completion_record"]
        path.write_text(path.read_text(encoding="utf-8").replace('"retried": 0', '"retried": 1'), encoding="utf-8")
        self.forged("is not the one it was written from")

    def test_a_mark_rewritten_over_an_incomplete_completion_record_reads_none(self):
        mark = self.marked()
        completion = self.root / mark["completion_record"]
        data = json.loads(completion.read_text(encoding="utf-8"))
        completion.write_text(json.dumps(dict(data, complete=False)), encoding="utf-8")
        path = self.root / mk.mark_path("work", mark["tip"])
        path.write_text(json.dumps(dict(mark, completion_sha256=mk.text_hash(completion.read_text(encoding="utf-8")))),
                        encoding="utf-8")
        self.forged("is not a complete review of")

    def test_a_mark_naming_another_completion_record_reads_none(self):
        mark = self.marked()
        path = self.root / mk.mark_path("work", mark["tip"])
        path.write_text(json.dumps(dict(mark, completion_record="docs/records/reviews/completions/x/y.json")),
                        encoding="utf-8")
        self.forged("the collector would not have written")

    def test_a_findings_record_edited_after_the_mark_reads_none(self):
        mark = self.marked(REPLY)
        path = self.root / mark["findings_record"]
        path.write_text(path.read_text(encoding="utf-8").replace("| open |", "| declined: no |"), encoding="utf-8")
        self.forged("changed after the mark was written")


class GateTests(Marked):
    """Criterion 40's unit half: the gate CI, `ws.py ready` and `ws.py merge` run, read from the head's tree."""

    def gate(self, publishing=False):
        return mk.gate(self.root, "main", "HEAD", publishing=publishing)

    def test_a_range_of_pages_alone_needs_no_mark(self):
        self.git("checkout", "-q", "-b", "pages", "main")
        self.commit("docs/playbooks/a.md", "# A, again\n")
        code, lines = self.gate()
        self.assertEqual(code, 0)
        self.assertIn("needs no mark", lines[0])

    def test_machinery_with_no_mark_fails(self):
        code, lines = self.gate()
        self.assertEqual(code, 1)
        self.assertIn("the range changes wslib/extra.py", lines[-1])
        self.assertIn("reads none", lines[-1])

    def test_a_marked_head_after_record_only_commits_passes(self):
        self.marked()
        code, lines = self.gate()
        self.assertEqual(code, 0, lines)

    def test_the_gate_reads_the_head_s_tree_not_the_working_copy(self):
        self.review()
        self.publish()
        self.mark()                      # written, not committed
        self.assertEqual(self.status()["answer"], "reviewed")
        self.assertEqual(self.gate()[0], 1)

    def test_a_code_commit_after_the_mark_fails(self):
        self.marked()
        self.commit("wslib/extra.py", "X = 7\n")
        code, lines = self.gate()
        self.assertEqual(code, 1)
        self.assertIn("reads delta", lines[-1])

    def test_a_clean_merge_from_main_near_the_branch_s_lines_still_matches_the_fingerprint(self):
        self.write("wslib/extra.py", "A = 0\nB = 0\nX = 1\nC = 0\n")
        self.git("add", "--", "wslib/extra.py")
        self.git("commit", "-q", "-m", "more")
        self.tip = self.head()
        self.push()
        self.marked()
        self.git("checkout", "-q", "main")
        self.commit("wslib/near.py", "N = 1\n")
        self.git("checkout", "-q", "work")
        self.git("merge", "-q", "--no-edit", "main")
        self.assertEqual(self.gate()[0], 0)

    def test_a_head_that_reads_reviewed_but_whose_patch_moved_fails(self):
        self.commit("request.txt", "Fix the sum, and say so.\n")
        self.tip = self.head()
        self.push()
        self.marked()
        self.git("checkout", "-q", "main")
        (self.root / "request.txt").chmod(0o755)
        self.git("update-index", "--chmod=+x", "request.txt")
        self.git("commit", "-q", "-m", "chmod")
        self.git("checkout", "-q", "work")
        self.git("merge", "-q", "--no-edit", "main")
        self.assertEqual(self.status(committed=True)["answer"], "reviewed")
        code, lines = self.gate()
        self.assertEqual(code, 1)
        self.assertIn("does not match the mark's fingerprint", lines[-1])
        self.assertIn("stacked on another that has since merged", lines[-1])

    def pin(self, sha):
        self.git("update-index", "--add", "--cacheinfo", f"160000,{sha},src/pinned")
        self.git("commit", "-q", "-m", "pin")

    def test_a_pin_bump_hidden_by_ignore_all_still_needs_a_mark(self):
        self.git("checkout", "-q", "main")
        self.write(".gitmodules", '[submodule "pinned"]\n\tpath = src/pinned\n\turl = ../p.git\n\tignore = all\n')
        self.git("add", "--", ".gitmodules")
        self.git("commit", "-q", "-m", "a pinned repository")
        self.pin(self.base)
        self.git("checkout", "-q", "-b", "bump")
        self.pin(self.tip)
        code, lines = self.gate()
        self.assertEqual(code, 1, lines)
        self.assertIn("the range changes src/pinned", lines[-1])
        self.assertNotEqual(mk.fingerprint(self.root, "main", "HEAD"), mk.fingerprint(self.root, "main", "main"))

    def test_a_change_to_gitmodules_needs_a_mark(self):
        self.git("checkout", "-q", "-b", "modules", "main")
        self.commit(".gitmodules", '[submodule "pinned"]\n\tpath = src/pinned\n\tignore = all\n')
        code, lines = self.gate()
        self.assertEqual(code, 1, lines)
        self.assertIn(".gitmodules", lines[-1])

    def test_an_agent_s_publish_of_a_workflow_change_is_refused(self):
        self.commit(".github/workflows/ci.yml", "name: ci\n")
        code, lines = self.gate(publishing=True)
        self.assertEqual(code, 1)
        self.assertIn(".github/workflows/ci.yml", lines[0])
        self.assertIn("a person does", lines[0])

    def test_the_machinery_list_is_the_base_s(self):
        manifest = json.loads((self.root / "workspace.json").read_text(encoding="utf-8"))
        manifest["parts"][0]["machinery"] = []
        self.write("workspace.json", json.dumps(manifest))
        self.git("add", "--", "workspace.json")
        self.git("commit", "-q", "-m", "drop the machinery list")
        code, lines = self.gate()
        self.assertEqual(code, 1, lines)        # wslib/ is machinery at the base, whatever the head's list says
        self.assertIn("the range changes wslib/extra.py", lines[-1])


class ReadyAndMergeTests(Marked):
    """`ws.py ready` and `ws.py merge` refuse a head the review gate refuses; both read the head with gh."""

    def gh(self, draft=True, base=None):
        head = self.head()
        view = {"number": 5, "state": "OPEN", "isDraft": draft, "baseRefName": "main", "headRefName": "work",
                "headRefOid": head, "isCrossRepository": False, "url": "u"}
        oids = {"baseRefName": "main", "baseRefOid": base or self.git("rev-parse", "main").strip(), "headRefOid": head}
        calls = []

        def call(words):
            calls.append(list(words))
            if words[:3] == ["gh", "pr", "view"] and "baseRefName,baseRefOid,headRefOid" in words:
                return 0, json.dumps(oids), ""
            if words[:3] == ["gh", "pr", "view"]:
                return 0, json.dumps(view), ""
            if words[:3] == ["gh", "pr", "ready"]:
                return 0, "", ""
            if words == ["gh", "api", "--hostname", "github.com", "repos/o/r"]:
                return 0, json.dumps({"default_branch": "main"}), ""
            raise AssertionError(words)
        return call, calls

    def setUp(self):
        super().setUp()
        self.git("checkout", "-q", "main")          # agents publish and merge here, as in this repository (L6)
        manifest = json.loads((self.root / "workspace.json").read_text(encoding="utf-8"))
        manifest["parts"].append({"use": "review_gate", "why": "agents publish and merge here",
                                  "merge_policy": {"github.com/o/r": "agent"}})
        self.write("workspace.json", json.dumps(manifest))
        self.write("outward-repos.json", json.dumps({"repositories": ["github.com/o/r"]}))
        self.git("add", "--", "workspace.json", "outward-repos.json")
        self.git("commit", "-q", "-m", "the merge policy")
        self.git("checkout", "-q", "work")
        self.git("remote", "set-url", "origin", "git@github.com:o/r.git")

    def in_process(self, root, base, argv):
        """The base's engine is this one here: the scratch workspace holds no ws.py."""
        code, lines = mk.gate(root, argv[argv.index("--base") + 1], argv[argv.index("--head") + 1],
                              publishing="--publishing" in argv, ready="--ready" in argv)
        return code, "\n".join(lines)

    def gate(self, root, base, head, **kw):
        return merge.review_gate(root, base, head, run=self.in_process, **kw)

    def test_ready_refuses_a_head_with_no_mark_and_publishes_a_marked_one(self):
        call, calls = self.gh()
        said = []
        self.assertEqual(merge.ready(self.root, 5, call=call, say=said.append, gate=self.gate), 1)
        self.assertFalse(any(c[:3] == ["gh", "pr", "ready"] for c in calls))
        self.assertIn("reads none", "\n".join(said))
        self.git("remote", "set-url", "origin", str(self.origin))
        self.marked()
        self.git("remote", "set-url", "origin", "git@github.com:o/r.git")
        call, calls = self.gh()
        self.assertEqual(merge.ready(self.root, 5, call=call, say=said.append, gate=self.gate), 0)
        self.assertIn(["gh", "pr", "ready", "5", "-R", "github.com/o/r"], calls)

    def test_ready_and_merge_refuse_a_code_commit_pushed_past_the_mark(self):
        self.git("remote", "set-url", "origin", str(self.origin))
        self.marked()
        self.commit("wslib/extra.py", "X = 8\n")
        self.git("remote", "set-url", "origin", "git@github.com:o/r.git")
        call, calls = self.gh()
        said = []
        self.assertEqual(merge.ready(self.root, 5, call=call, say=said.append, gate=self.gate), 1)
        self.assertIn("reads delta", "\n".join(said))
        call, calls = self.gh(draft=False)
        self.assertEqual(merge.merge(self.root, 5, call=call, say=said.append, gate=self.gate), 1)
        self.assertFalse(any(c[:3] == ["gh", "pr", "merge"] for c in calls))

    def test_a_base_whose_engine_has_no_gate_says_a_person_merges(self):
        usage = "usage: ws.py review [-h] {round,collect,status,cap} ...\nws.py review: error: argument " \
                "review_command: invalid choice: 'gate'"
        refused = merge.review_gate(self.root, self.base, self.tip, run=lambda root, base, argv: (2, usage))
        self.assertEqual(len(refused), 1)
        self.assertIn("has no review gate", refused[0])
        self.assertIn("a person publishes and merges", refused[0])

    def test_any_other_failure_of_the_base_s_engine_is_reported_as_it_said(self):
        refused = merge.review_gate(self.root, self.base, self.tip,
                                    run=lambda root, base, argv: (2, "ws: review: git diff failed: bad object"))
        self.assertIn("could not run the review gate (exit 2): ws: review: git diff failed", refused[0])
        self.assertNotIn("a person publishes", refused[0])

    def test_a_head_this_clone_does_not_hold_is_refused(self):
        self.assertIn("does not hold the head", merge.review_gate(self.root, "a" * 40, "b" * 40)[0])

    def test_an_already_published_pull_request_is_left_as_it_is(self):
        call, calls = self.gh(draft=False)
        self.assertEqual(merge.ready(self.root, 5, call=call, say=quiet, gate=self.gate), 0)
        self.assertFalse(any(c[:3] == ["gh", "pr", "ready"] for c in calls))


class CarryTests(Collecting):
    """L2's "For L3" items on carrying earlier rows: a stacked branch has a way through, and a folder this branch's
    reflog shows as its old name is never dropped unasked."""

    def test_a_branch_stacked_on_another_that_merges_its_later_round_collects(self):
        self.session()
        self.collect()                                   # work's record at its first commit
        self.git("checkout", "-q", "-b", "stack")
        self.commit("other.py", "Y = 1\n")
        self.tip = self.head()
        self.session(branch="stack")
        self.collect(branch="stack")                     # stack's record carries work's
        self.git("checkout", "-q", "work")
        self.commit("calc.py", "def add(a, b):\n    return b + a\n")
        self.tip = self.head()
        self.session()
        self.collect()                                   # work's later round
        self.git("checkout", "-q", "stack")
        self.git("merge", "-q", "--no-edit", "work")
        self.tip = self.head()
        self.session(branch="stack")
        completion = self.collect(branch="stack")
        self.assertTrue(completion["earlier_findings"].startswith("docs/records/reviews/findings/stack/"))

    def test_an_unplaced_record_under_this_branch_s_old_name_is_refused(self):
        self.session()
        self.collect()
        self.git("branch", "-m", "work", "renamed")
        self.write("calc.py", "def add(a, b):\n    return a + b + 0\n")
        self.git("add", "--", "calc.py")
        self.git("commit", "-q", "--amend", "-m", "calc.py")
        self.tip = self.head()
        self.session(branch="renamed")
        with self.assertRaises(c.CollectError) as caught:
            self.collect(branch="renamed")
        self.assertIn("docs/records/reviews/findings/work/", str(caught.exception))
        self.assertIn("--carry", str(caught.exception))
        self.assertEqual(c.old_names(self.root, "renamed"), {"work"})


class CollectRefusalTests(Collecting):
    """The collector's refusals a mutation sweep of wslib/collect.py found no test for (M4 slice L3, L2's "For L3")."""

    def why_not(self, record=None):
        completion = self.collect()
        return completion["dimensions"][0]["attempts"][0]["why_not"]

    def test_an_empty_reply_is_named_as_none(self):
        template = d.load_template(self.root, "review-dimension")
        self.assertEqual(c.judge(template, self.values(), "  \n")[:2], (False, "the transcript holds no reply"))

    def test_a_re_check_whose_prompt_names_no_row_is_not_complete(self):
        template = d.load_template(self.root, "review-recheck")
        values = {"rows": "", "base commit": self.base, "tip commit": self.tip, "tier": "driver"}
        self.assertEqual(c.judge(template, values, "Re-check complete")[:2], (False, "its prompt names no row"))

    def test_a_transcript_with_a_line_that_is_not_json_does_not_count(self):
        self.session()
        with self.transcript.open("a", encoding="utf-8") as handle:
            handle.write("not json\n")
        record = d.records(self.root, "work")[0]
        record["transcript_sha256"] = __import__("hashlib").sha256(self.transcript.read_bytes()).hexdigest()
        d._write(self.root, record)
        self.assertEqual(self.why_not(), "its transcript holds a line that is not JSON")

    def test_a_record_of_a_tool_with_no_adapter_does_not_count(self):
        record = self.session()
        d._write(self.root, dict(record, tool="other-tool"))
        self.assertEqual(self.why_not(), "no adapter reads the tool 'other-tool'")

    def test_a_record_of_a_template_that_is_gone_does_not_count(self):
        record = self.session()
        with self.assertRaises(c.Refused) as caught:
            c.verify(self.root, dict(record, template="no-such-template"), self.tip, d.ADAPTERS, self.home)
        self.assertIn("no-such-template", str(caught.exception))

    def test_a_session_whose_transcript_is_not_on_this_machine_does_not_count(self):
        self.session()
        self.transcript.unlink()
        self.assertIn("no transcript of the session", self.why_not())


class GateHookTests(unittest.TestCase):
    """What review_gate says, for each refusal its cases share with another (the cases check only allow or refuse)."""

    def said(self, command, review=None):
        from parts import review_gate
        return review_gate.decide({"version": 1, "command": command, "review": review or {}}, {}) or ""

    def test_each_refusal_says_its_own_reason(self):
        self.assertIn("opens as a draft", self.said("gh pr create --title x --body y"))
        self.assertIn("gh pr ready publishes a pull request past the review gate", self.said("gh pr ready 5"))
        self.assertIn("an agent merges no pull request through gh", self.said("gh pr merge 5"))
        self.assertIn("python3 ws.py merge", self.said("gh api -X PUT repos/o/r/pulls/5/merge"))
        self.assertIn("--input", self.said("gh api repos/o/r/pulls --input body.json"))
        self.assertIn("was not worked out", self.said("gh pr create --draft --title x"))

    def test_a_windows_path_in_any_spelling_is_one_path(self):
        from parts import review_gate
        forms = ("C:\\Users\\x\\ws", "c:/users/x/ws", "/c/Users/x/ws", "C:/Users/x/ws/")
        self.assertEqual({review_gate._norm(f, windows=True) for f in forms}, {"c:/users/x/ws"})
        event = {"worktrees": {"tops": ["/c/Users/x/ws"], "cwd": "C:\\Users\\x\\ws"}}
        self.assertTrue(review_gate._own_top("C:\\Users\\x\\ws\\ws.py", review_gate._tops(event), windows=True))
        self.assertTrue(review_gate._above("c:/users/x/ws/docs/records", event))
        self.assertFalse(review_gate._above("c:/users/x/elsewhere/docs/records", event))

    def test_on_posix_a_one_letter_folder_is_no_drive(self):
        from parts import review_gate
        self.assertEqual(review_gate._norm("/c/Users/x/ws"), "/c/users/x/ws")
        event = {"version": 1, "cwd": "/w", "worktrees": {"tops": ["/w"], "cwd": "/w"}}
        self.assertTrue(review_gate._above("/w/docs", event))
        self.assertTrue(review_gate._own_top("/w/ws.py", review_gate._tops(event)))
        for command in ("rm -rf docs", "rm -rf /w/docs", "mv docs/records /tmp/x"):
            self.assertIsNotNone(review_gate.decide(dict(event, command=command), {}), command)
        carry = "python3 ws.py review collect --carry docs/records/reviews/findings/m4-x/0123456789ab.md"
        self.assertIsNone(review_gate.decide(dict(event, command=carry), {}))

    def test_the_options_of_gh_pr_create_are_read_as_gh_reads_them(self):
        from wslib import prcalls, shell

        def read(command):
            return prcalls.pull_request(shell.analyze(command)[0]["gh"])
        self.assertFalse(read("gh pr create --title -d")["draft"])
        self.assertFalse(read("gh pr create --draft=false")["draft"])
        self.assertTrue(read("gh pr create --draft=true")["draft"])
        self.assertTrue(read("gh pr create -fd")["draft"])
        self.assertFalse(read("gh pr create -bd")["draft"])          # -b takes "d" as the body
        self.assertEqual(read("gh pr create -d -H m4/x -B main")[("head")], "m4/x")
        self.assertEqual(read("gh pr create -d --base=dev")["base"], "dev")
        self.assertIn("--input", read("gh api repos/o/r/pulls --input b.json")["unread"])
        self.assertEqual(read("gh api repos/o/r/pulls/5/merge")["kind"], "merge")
        self.assertIsNone(read("gh api repos/o/r/pulls"))            # a GET lists pull requests


class CarriedRecordTests(Collecting):
    """Fix round 2 (N3): a carried findings record is read against the completion record beside it."""

    def setUp(self):
        super().setUp()
        self.session(reply=REPLY.replace("should-fix", "blocker"))
        self.earlier = self.root / self.collect()["findings_record"]
        self.first = self.tip
        self.commit("calc.py", "def add(a, b):\n    return b + a\n")
        self.tip = self.head()
        self.session(values=self.values(base=self.first), reply=NONE)
        self.session("whole-branch", values=self.values(), whole_branch=True, reply=NONE)

    def refused(self, text):
        with self.assertRaises(c.CollectError) as caught:
            self.collect()
        self.assertIn(text, str(caught.exception))

    def test_a_blocker_lowered_to_a_nit_is_refused(self):
        self.earlier.write_text(self.earlier.read_text(encoding="utf-8").replace("| blocker |", "| nit |"),
                                encoding="utf-8")
        self.refused("row 1 changed")

    def test_a_deleted_row_is_refused(self):
        text = self.earlier.read_text(encoding="utf-8")
        self.earlier.write_text("".join(l for l in text.splitlines(keepends=True) if not l.startswith("| 1 |")),
                                encoding="utf-8")
        self.refused("row 1 changed")

    def test_a_carries_line_edited_is_refused(self):
        text = self.earlier.read_text(encoding="utf-8")
        self.earlier.write_text(text.replace("Carries: none", "Carries: docs/records/reviews/findings/x/y.md"),
                                encoding="utf-8")
        self.refused("Carries: or Set aside: line")

    def test_a_header_deleted_or_pointed_elsewhere_is_refused(self):
        text = self.earlier.read_text(encoding="utf-8")
        for name, changed in (("deleted", text.replace(f"### Review of {self.first}\n", "")),
                              ("at the base", text.replace(f"### Review of {self.first}", f"### Review of {self.base}")),
                              ("at the new tip", text.replace(f"### Review of {self.first}", f"### Review of {self.tip}"))):
            with self.subTest(name):
                self.earlier.write_text(changed, encoding="utf-8")
                self.refused("`### Review of`")
        self.earlier.write_text(text, encoding="utf-8")
        self.assertTrue(self.collect()["earlier_findings"])

    def test_a_findings_record_with_no_completion_record_is_refused(self):
        c.completion_path(self.root, "work", self.first).unlink()
        self.refused("has no completion record beside it")

    def test_a_set_aside_line_edited_is_refused(self):
        text = self.earlier.read_text(encoding="utf-8")
        self.earlier.write_text(text.replace("Set aside: none", "Set aside: docs/records/reviews/findings/x/y.md"),
                                encoding="utf-8")
        self.refused("Carries: or Set aside: line")

    def test_a_disposition_alone_is_the_author_s(self):
        self.dispose("declined: the spec defines it so; accepted by RT 2026-11-30")
        self.assertTrue(self.collect()["complete"])


class LaterImportTests(unittest.TestCase):
    """mark.py names the collector's folders and slugs without loading it (round 4); they must stay the same."""

    def test_the_names_mark_py_keeps_are_the_collector_s(self):
        self.assertEqual((mk.COMPLETIONS, mk.FINDINGS), (c.COMPLETIONS, c.FINDINGS))
        for text in ("m4/l3", "Feature_X  y", "--"):
            self.assertEqual(mk._slug(text), d.slug(text))
        from wslib import review as r
        for path, entries in (("wslib/x.py", ["wslib/"]), ("ws.py", ["ws.py"]), ("parts/a.cases.json", ["parts/*.json"]),
                              ("docs/a.md", ["wslib/", "*.py"]), ("a/b.py", ["*.py"])):
            self.assertEqual(mk._matches(path, entries), r._matches(path, entries), path)


class PullRequestFactTests(Marked):
    """The review fact's answers when git cannot say, or the branch is unborn (perf round 1)."""

    def facts(self, command):
        from wslib import gitrules, shell
        call = shell.analyze(command)[0]
        target = {"destinations": [{"host": "github.com", "owner": "o", "name": "r", "url": None}]}
        found = mk.pull_request_facts(self.root, command, str(self.root), targets={gitrules.target_key(call): target})
        return next(iter(found.values()))

    def test_remotes_git_cannot_read_leave_the_pull_request_unresolved(self):
        with unittest.mock.patch("wslib.shellfacts._remotes", return_value=None):
            fact = self.facts("gh pr create --draft --repo o/r")
        self.assertIn("remotes", fact.get("unresolved") or "")

    def test_an_unborn_branch_origin_holds_is_judged_by_its_name(self):
        self.git("remote", "set-url", "origin", "git@github.com:o/r.git")
        self.git("update-ref", "refs/remotes/origin/orph", self.tip)
        self.git("checkout", "-q", "--orphan", "orph")
        fact = self.facts("gh pr create --draft")
        self.assertEqual(fact.get("head"), "orph", fact)


class TranscriptPlaceTests(unittest.TestCase):
    """Claude Code's adapter finds a transcript under any project folder in the home folder it is given, so the
    folder's name, which Claude Code makes from the session's path (C--Users-me-ws on Windows), takes no part."""

    def test_a_windows_style_project_folder_is_found(self):
        import tempfile
        with tempfile.TemporaryDirectory() as home:
            for folder in ("C--Users-me-ws", "-Users-me-ws"):
                place = pathlib.Path(home) / ".claude" / "projects" / folder
                place.mkdir(parents=True)
                (place / f"{folder}-s.jsonl").write_text("{}\n", encoding="utf-8")
                self.assertEqual(d.ClaudeCode().transcript(f"{folder}-s", home), place / f"{folder}-s.jsonl")

    def test_with_no_home_given_it_reads_python_s_home_folder(self):
        with unittest.mock.patch("pathlib.Path.home", return_value=pathlib.Path("/nowhere")):
            self.assertIsNone(d.ClaudeCode().transcript("abc"))


class StoreReaderTests(Marked):
    """Perf round 3: the store reader, the wave's errors and a ref that moves under it."""

    def test_a_thousand_marks_are_read_without_hanging(self):
        import threading
        for number in range(1000):
            path = self.root / mk.MARKS / "junk" / f"{number:012x}.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps({"filler": "x" * 2000}), encoding="utf-8")
        self.git("add", "--", "docs/records/reviews")
        self.git("commit", "-q", "-m", "junk marks")
        found = []
        reader = threading.Thread(target=lambda: found.append(mk.marks(mk.Source(self.root, self.head()))), daemon=True)
        reader.start()
        reader.join(30)
        self.assertFalse(reader.is_alive(), "reading the store hung")
        self.assertEqual(len(found[0]), 1000)

    def facts(self):
        from wslib import gitrules, shell
        self.git("remote", "set-url", "origin", "git@github.com:o/r.git")
        command = "gh pr create --draft"
        call = shell.analyze(command)[0]
        target = {"destinations": [{"host": "github.com", "owner": "o", "name": "r", "url": None}]}
        return next(iter(mk.pull_request_facts(self.root, command, str(self.root),
                                               targets={gitrules.target_key(call): target}).values()))

    def test_a_reader_that_raises_leaves_the_pull_request_unresolved(self):
        with unittest.mock.patch.object(mk, "_history", side_effect=OSError("git vanished")):
            self.assertIn("git vanished", self.facts().get("unresolved") or "")

    def test_a_ref_that_moves_under_the_wave_is_read_again_by_commit(self):
        import threading
        real, real_refs, calls, read = mk._history, mk._refs, [], threading.Event()

        def refs_then_signal(folder):
            found = real_refs(folder)
            read.set()
            return found

        def move_then_read(folder, tip, exclude):
            calls.append(tip)
            if len(calls) == 1:    # a fetch moves origin/work after for-each-ref read it, before the wave reads it
                read.wait(10)
                self.git("update-ref", "refs/remotes/origin/work", self.base)
            return real(folder, tip, exclude)
        with unittest.mock.patch.object(mk, "_history", side_effect=move_then_read), \
                unittest.mock.patch.object(mk, "_refs", side_effect=refs_then_signal):
            fact = self.facts()
        self.git("update-ref", "refs/remotes/origin/work", self.tip)
        self.assertEqual(calls, ["refs/remotes/origin/work", self.tip], "the wave was not read again by commit")
        self.assertEqual(fact.get("pushed"), self.tip)
        self.assertEqual(fact.get("needs"), ["wslib/extra.py"], fact)


class FirstPushTests(Marked):
    """A branch's first push names no earlier commit, so CI judges its commits from the merge base with main."""

    def test_the_zeros_a_first_push_names_become_the_merge_base(self):
        from wslib import runner
        self.assertEqual(runner.first_push_base(self.root, "0" * 40), self.base)
        self.assertEqual(runner.first_push_base(self.root, self.tip), self.tip)
        self.assertEqual(runner.first_push_base(self.root, "0" * 40, "main"), "0" * 40)   # main itself: no base
        self.git("update-ref", "-d", "refs/remotes/origin/main")
        self.git("branch", "-D", "main")
        self.assertEqual(runner.first_push_base(self.root, "0" * 40), "0" * 40)

    def test_a_force_push_s_old_tip_becomes_the_merge_base(self):
        """A force-push names, as the commit before it, the old tip, which the rewritten branch does not hold: the
        clone may not have it, or has it off the branch's line. Its commits are judged from the merge base too."""
        from wslib import runner
        missing = "1234567890abcdef1234567890abcdef12345678"
        self.assertEqual(runner.first_push_base(self.root, missing), self.base)
        self.git("checkout", "-q", "-b", "old", self.base)
        self.commit("old.txt", "the tip before the force-push\n")
        old = self.head()
        self.git("checkout", "-q", "work")
        self.assertEqual(runner.first_push_base(self.root, old), self.base)
        self.assertEqual(runner.first_push_base(self.root, self.base), self.base)    # on the branch's line: kept
        self.assertEqual(runner.first_push_base(self.root, missing, "main"), missing)   # main itself: kept, fails closed

    def test_a_branch_pushed_on_main_s_line_brings_nothing_main_lacks(self):
        """A new branch pushed at main's tip or behind it, and a force-push that resets a branch onto main's line, are
        judged from the head itself when the ref pushed is not main; main's own creation still fails closed."""
        from wslib import runner
        main = self.git("rev-parse", "main").strip()
        missing = "1234567890abcdef1234567890abcdef12345678"
        for base in ("0" * 40, missing):
            with self.subTest(base=base[:8]):
                self.assertEqual(runner.first_push_base(self.root, base, "main", "refs/heads/feature"), main)
                self.assertEqual(runner.first_push_base(self.root, base, "main", "refs/heads/main"), base)
                self.assertEqual(runner.first_push_base(self.root, base, "main", "refs/pull/5/merge"), base)
                self.assertEqual(runner.first_push_base(self.root, base, "main"), base)

    def test_a_base_that_reads_as_an_option_is_kept_unread(self):
        from wslib import runner
        self.assertEqual(runner.first_push_base(self.root, "--output=x", ref="refs/heads/feature"), "--output=x")
        self.assertFalse((self.root / "x").exists())


if __name__ == "__main__":
    unittest.main()
