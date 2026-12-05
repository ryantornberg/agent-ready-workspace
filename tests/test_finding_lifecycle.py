"""M4 slice L4: the finding lifecycle. Criteria 41 and 42.

`review mark` refuses a row the author settled by a change that names no check, a declined row that names no place
where the defect now lives, and a deferred row whose defect register row is closed or missing. `ws.py defects check`
fails a deferred finding whose register row is closed or missing. The collector's report shows the person at most five
nits and a count of the rest, while the findings record keeps every row. `review accept` refuses an agent's session.
Each test builds a throwaway workspace, as tests/test_review_mark.py does. No agent runs here.

Run: python3 -m unittest tests.test_finding_lifecycle -b
"""
import os
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from wslib import collect as c  # noqa: E402
from wslib import defects  # noqa: E402
from wslib import dispatch as d  # noqa: E402
from wslib import mark as mk  # noqa: E402
from tests.test_review_collect import Collecting  # noqa: E402
from tests.test_review_mark import REPLY, TERMINAL, Marked, quiet  # noqa: E402

REGISTER = """---
kind: record
---

# Defect register

## Open

| Found | Where | What | Evidence | State |
|---|---|---|---|---|
| 2026-12-05 | `calc.py`, `add` | add takes no third number. | Read at the tip. | open |
| 2026-12-05 | `docs/a.md`, "The sum" | The heading's text is wrong. | Read at the tip. | open |

## Closed

| Found | Where | What | Evidence | Closed | How |
|---|---|---|---|---|---|
| 2026-12-01 | `calc.py`, `sub` | There was no sub. | Read. | 2026-12-02 | fixed: abc1234 |
"""

NITS = ("| # | Severity | Kind | Where | Finding | Evidence |\n|---|---|---|---|---|---|\n"
        "| 1 | blocker | obvious-fix | calc.py:2 | add is wrong | read calc.py, verified |\n"
        + "".join(f"| {n} | nit | obvious-fix | calc.py:{n} | nit number {n - 1} | read calc.py, verified |\n"
                  for n in range(2, 10))
        + "\nFindings: 9\nDimension complete: {dimension}")
TWO_NITS = ("| # | Severity | Kind | Where | Finding | Evidence |\n|---|---|---|---|---|---|\n"
            "| 1 | nit | obvious-fix | calc.py:1 | security nit one | read, verified |\n"
            "| 2 | nit | obvious-fix | calc.py:2 | security nit two | read, verified |\n"
            "\nFindings: 2\nDimension complete: {dimension}")


def row(disposition, number="1", dimension="code", severity="should-fix"):
    return [number, dimension, severity, "obvious-fix", "calc.py:2", "add has no test", "read, verified", disposition]


class Lifecycle(Marked):
    def setUp(self):
        super().setUp()
        self.write("tests/test_calc.py", "import unittest\n\n\nclass CalcTests(unittest.TestCase):\n"
                                         "    def test_add_of_two_negatives(self):\n        pass\n")
        self.write("parts/sums.py", "KIND = 'check'\n")
        self.write("parts/sums.cases.json", '[{"name": "a sum of two negatives fails"}]\n')
        self.write("docs/records/instruction-reviews/2026-12-05-a.md", "# A\n")
        self.git("add", "--", "tests/test_calc.py", "parts/sums.py", "parts/sums.cases.json",
                 "docs/records/instruction-reviews")
        self.git("commit", "-q", "-m", "a test, a part and a record")
        self.tip = self.head()
        self.checks = mk.Checks(self.root)

    def register(self, text=REGISTER):
        self.write(defects.REGISTER, text)
        return defects.register(self.root)


class FixedRowTests(Lifecycle):
    """Criterion 41: "fixed" names the check that fails without the fix, or the mark is refused."""

    def test_a_fix_claim_names_a_check_that_exists(self):
        cases = [
            ("fixed in abc1234: test_add_of_two_negatives", True),
            ("fixed in abc1234: `CalcTests` fails without it", True),
            ("fixed in abc1234: `sums`", True),
            ("fixed in abc1234: `sums#a sum of two negatives fails`", True),
            ("fixed in abc1234: tests/test_calc.py", True),
            ("fixed in abc1234: docs/records/instruction-reviews/2026-12-05-a.md", True),
            ("fixed in abc1234: `git grep -n add calc.py` printed nothing before", True),
            ("fixed in abc1234: a page, so no test", False),
            ("fixed in abc1234: test_that_does_not_exist", False),
            ("fixed in abc1234: `nosuchpart`", False),
            ("fixed in abc1234: `sums#a case it does not have`", False),
            ("fixed in abc1234: the sums check", False),          # a part's name outside backticks is a word
            ("done in abc1234: the sum is right now", False),     # any disposition that claims a fix
            ("fixed", False),
        ]
        for disposition, passes in cases:
            with self.subTest(disposition):
                why = mk.fixed_without_check(row(disposition), self.checks)
                self.assertEqual(why is None, passes, why)
                if not passes:
                    self.assertIn("names no check that fails without the fix", why)

    def test_open_declined_deferred_and_duplicate_rows_claim_no_fix(self):
        for disposition in ("open", "declined: calc.py", "deferred: x", "duplicate of row 2"):
            with self.subTest(disposition):
                self.assertIsNone(mk.fixed_without_check(row(disposition), self.checks))

    def test_the_mark_refuses_a_fixed_row_that_names_no_check(self):
        self.review(REPLY)
        self.settle(1, "fixed in abc1234: the sum is right now")
        self.publish()
        self.refused("row 1 is marked 'fixed in abc1234: the sum is right now' and names no check that fails without "
                     "the fix")

    def delta(self, disposition):
        """The first round's row settled with `disposition`, the test committed, then a delta round whose re-check
        confirms the row; the records committed and pushed."""
        self.review(REPLY)
        earlier, first = self.findings_file, self.tip
        self.settle(1, disposition, path=earlier)
        with (self.root / "tests/test_calc.py").open("a", encoding="utf-8") as handle:
            handle.write("        self.assertEqual(-1 + -1, -2)\n")
        self.git("add", "--", "tests/test_calc.py")
        self.git("commit", "-q", "-m", "the test")
        self.tip = self.head()
        rows = d._rows(self.root, f"{earlier.relative_to(self.root).as_posix()}#review-of-{first}:1", "rows")
        self.session(values=self.values(base=first))
        self.session("whole-branch", values=self.values(), whole_branch=True)
        self.session("re-check", "review-recheck",
                     reply="1, confirmed, test_add_of_two_negatives, verified\nRe-check complete",
                     values={"rows": rows, "base commit": first, "tip commit": self.tip, "tier": "driver"})
        completion = self.collect()
        self.assertTrue(completion["complete"], completion["not_complete"])
        self.findings_file = self.root / completion["findings_record"]
        self.publish()

    def test_a_fixed_row_that_names_its_test_and_was_re_checked_is_marked(self):
        self.delta("fixed in the next commit: test_add_of_two_negatives")
        self.mark()

    def test_a_re_checked_fixed_row_that_names_no_check_is_still_refused(self):
        self.delta("fixed in the next commit: the test now passes")
        self.refused("names no check that fails without the fix")


class DeclinedRowTests(Lifecycle):
    """Criterion 41: a decline names where the defect now lives, or the mark is refused."""

    def test_a_decline_names_a_path_a_tracker_key_or_a_register_row(self):
        found = self.register()
        cases = [
            ("declined: calc.py defines the sum this way", True),
            ("declined: `tests/test_calc.py` already covers it", True),
            ("declined: calc.py:2 is right, read at the tip", True),
            ("declined: tracked as SEC-12", True),
            ('declined: the defect register row "calc.py, sub" closed it', True),
            ('declined: as the register row "`calc.py`, `add`" says', True),
            ("declined: not a fault", False),
            ("declined: the spec defines it so; accepted by RT 2026-11-30", False),
            ("declined: nosuch/file.py defines it", False),
            ('declined: the register row "the mul row"', False),
            ("declined: ../outside.py", False),
        ]
        for disposition, passes in cases:
            with self.subTest(disposition):
                why = mk.declined_without_home(row(disposition), self.root, found)
                self.assertEqual(why is None, passes, why)

    def test_the_mark_refuses_a_declined_row_with_no_home(self):
        self.review(REPLY)
        self.settle(1, "declined: not a fault here")
        self.publish()
        self.refused("row 1 is declined and names no place where the defect now lives")

    def test_a_declined_row_with_a_home_is_marked(self):
        self.review(REPLY)
        self.settle(1, "declined: calc.py defines the sum this way, as the request asks")
        self.publish()
        self.mark()


class DeferredRowTests(Lifecycle):
    """Criterion 41: a deferred row names an open row of the defect register; `ws.py defects check` fails one whose
    row is closed or missing, and so does the mark."""

    def test_a_deferral_is_judged_against_the_register(self):
        found = self.register()
        cases = [
            ('deferred: defect register row "calc.py, add"', None),
            ('deferred: defect register row "`calc.py`, `add`"', None),
            ("deferred: defect register row “calc.py, add”", None),
            ('deferred: defect register row "docs/a.md, "The sum""', None),         # a Where cell with quotes
            ('deferred: defect register row "calc.py, sub"', "which is closed"),
            ('deferred: defect register row "calc.py, mul"', "which is the Where cell of no row"),
            ("deferred: to the next pull request", "names no row of the defect register"),
            ("declined: calc.py", None),
            ("open", None),
        ]
        for disposition, text in cases:
            with self.subTest(disposition):
                why = defects.deferred_problem(row(disposition), found)
                if text is None:
                    self.assertIsNone(why)
                else:
                    self.assertIn(text, why or "")

    def test_with_no_register_every_deferral_fails(self):
        found = defects.register(self.root)
        self.assertFalse(found["found"])
        self.assertIn("there is no defect register",
                      defects.deferred_problem(row('deferred: defect register row "calc.py, add"'), found))

    def test_a_table_outside_open_and_closed_is_not_read(self):
        found = self.register(REGISTER + "\n## Notes\n\n| Found | Where |\n|---|---|\n| x | `calc.py`, `div` |\n")
        self.assertNotIn("calc.py, div", found["open"] | found["closed"])

    def test_the_mark_refuses_a_deferral_to_a_closed_or_missing_row(self):
        self.review(REPLY)
        self.register()
        for disposition, text in (('deferred: defect register row "calc.py, sub"', "which is closed"),
                                  ("deferred: to the next pull request", "names no row of the defect register")):
            with self.subTest(disposition):
                self.settle(1, disposition)
                self.publish()
                self.refused(f"row 1 is deferred", text)
        self.settle(1, 'deferred: defect register row "calc.py, add"')
        self.publish()
        self.mark()

    def test_defects_check_reads_the_branch_s_newest_findings_record(self):
        self.review(REPLY)
        self.register()
        lines = []
        self.assertEqual(defects.newest_record(self.root, "work"), self.findings_file)
        self.settle(1, 'deferred: defect register row "calc.py, sub"')
        self.assertEqual(defects.check(self.root, out=lines.append), 1)
        self.assertIn("which is closed", "\n".join(lines))
        self.settle(1, 'deferred: defect register row "calc.py, add"')
        self.assertEqual(defects.check(self.root, out=lines.append), 0)
        self.settle(1, "deferred: to the next pull request")
        self.assertEqual(defects.check(self.root, record=self.findings_file, out=lines.append), 1)

    def test_a_later_record_is_the_newest(self):
        self.review(REPLY)
        first = self.findings_file
        self.publish()
        self.commit("calc.py", "def add(a, b):\n    return b + a\n")
        self.tip = self.head()
        self.session(values=self.values(base=self.git("rev-parse", "HEAD~2").strip()))
        later = self.root / self.collect()["findings_record"]
        self.assertNotEqual(first, later)
        self.assertEqual(defects.newest_record(self.root, "work"), later)

    def test_no_record_on_the_branch_passes_and_says_so(self):
        lines = []
        self.assertEqual(defects.check(self.root, out=lines.append), 0)
        self.assertIn("No findings record of work", lines[0])

    def test_the_command_exits_1_on_a_deferral_to_a_closed_row(self):
        self.review(REPLY)
        self.register()
        self.settle(1, 'deferred: defect register row "calc.py, sub"')
        done = subprocess.run([sys.executable, str(ROOT / "ws.py"), "--root", str(self.root), "defects", "check"],
                              capture_output=True, text=True)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("which is closed", done.stdout)


class NitCapTests(Collecting):
    """Criterion 42: a review with more than five nits reports five and a count to the person, while its findings
    record keeps every row."""

    def test_five_nits_and_a_count_are_reported_and_the_record_keeps_every_row(self):
        self.session(reply=NITS)
        completion = self.collect()
        lines = []
        c.report(completion, out=lines.append, root=self.root)
        text = "\n".join(lines)
        shown = [line for line in lines if line.startswith("  row ")]
        self.assertEqual(len(shown), 6, text)                     # the blocker, then five nits
        self.assertIn("blocker", shown[0])
        self.assertEqual(sum(1 for line in shown if ", nit, " in line), 5)
        self.assertIn("3 more nits, not shown: rows 7, 8, 9, in the findings record.", text)
        rows = c.read_findings(self.root / completion["findings_record"])["rows"]
        self.assertEqual([r[0] for r in rows], [str(n) for n in range(1, 10)])
        self.assertEqual(sorted(completion["rows"], key=int), [str(n) for n in range(1, 10)])

    def test_each_dimension_s_first_nit_comes_before_any_second(self):
        self.session(reply=NITS)
        self.session("security", values=self.values("security"), reply=TWO_NITS)
        completion = self.collect()
        listed, left = c.shown(c.read_findings(self.root / completion["findings_record"])["rows"], completion)
        nits = [r[5] for r in listed if r[2] == "nit"]
        self.assertEqual(nits[:2], ["nit number 1", "security nit one"])
        self.assertEqual(nits[2:4], ["nit number 2", "security nit two"])
        self.assertEqual(len(nits), 5)
        self.assertEqual(len(left), 5)

    def test_five_nits_or_fewer_are_all_shown(self):
        self.session(reply=TWO_NITS.replace("security ", ""))
        completion = self.collect()
        lines = []
        c.report(completion, out=lines.append, root=self.root)
        self.assertEqual(sum(1 for line in lines if line.startswith("  row ")), 2)
        self.assertFalse(any("not shown" in line for line in lines))

    def test_the_template_draws_the_line_and_asks_for_every_nit(self):
        blocking = d.load_template(self.root, "review-dimension").fill(self.values())
        advisory = d.load_template(self.root, "advisory-dimension").fill(self.values("reuse", tier="worker"))
        self.assertIn("A finding blocks when the change must not merge with it", blocking)
        for text in (blocking, advisory):
            self.assertIn("List every finding, nits too. The person is shown five nits and a count of the rest", text)


class AcceptTests(Marked):
    """`review accept` is a person's command: it refuses an agent's session itself, beside the person_only hook."""

    def test_accept_refuses_an_agent_s_session_and_standard_input_that_is_not_a_terminal(self):
        for environ, stdin, text in (({"CLAUDECODE": "1"}, TERMINAL, "CLAUDECODE is set"),
                                     ({d.ENVIRONMENT: "1"}, TERMINAL, f"{d.ENVIRONMENT} is set"),
                                     ({}, open(os.devnull), "standard input is not a terminal")):
            with self.subTest(text):
                with self.assertRaises(mk.MarkError) as caught:
                    mk.accept(self.root, out=quiet, stdin=stdin, environ=environ)
                self.assertIn(text, str(caught.exception))
                if stdin is not TERMINAL:
                    stdin.close()

    def test_the_command_refuses_in_an_agent_s_session(self):
        done = subprocess.run([sys.executable, str(ROOT / "ws.py"), "--root", str(self.root), "review", "accept"],
                              capture_output=True, text=True, env=dict(os.environ, CLAUDECODE="1"),
                              stdin=subprocess.DEVNULL)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn("a person accepts a rebased mark from a terminal", done.stderr)


if __name__ == "__main__":
    unittest.main()
