"""M4 slice L4: the finding lifecycle. Criteria 41 and 42.

`review mark` refuses a row the author settled by a change that names no check, a declined row that names no place
where the defect now lives, and a deferred row whose defect register row is closed or missing. `ws.py defects check`
fails a deferred finding whose register row is closed or missing. The collector's report shows the person at most five
nits and a count of the rest, while the findings record keeps every row. `review accept` refuses an agent's session.
Each test builds a throwaway workspace, as tests/test_review_mark.py does. No agent runs here.

Run: python3 -m unittest tests.test_finding_lifecycle -b
"""
import argparse
import contextlib
import io
import json
import os
import pathlib
import subprocess
import sys
import unittest
import unittest.mock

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
        self.write("tests/test_calc.py", "import unittest\n\n\nclass Helper:\n    pass\n\n\n"
                                         "class CalcTests(unittest.TestCase):\n"
                                         "    def test_add_of_two_negatives(self):\n        pass\n")
        self.write("parts/sums.py", "KIND = 'check'\n")
        self.write("parts/sums.cases.json", '[{"name": "a sum of two negatives fails"}]\n')
        self.write("docs/records/instruction-reviews/2026-12-05-a.md", "# A\n")
        manifest = json.loads((self.root / "workspace.json").read_text(encoding="utf-8"))
        manifest["parts"].append({"use": "sums", "why": "a part a fix may name"})
        self.write("workspace.json", json.dumps(manifest))
        self.write("parts/unlisted.py", "KIND = 'check'\n")
        for name in (".gitignore", "LICENSE", "kit.lock.json"):
            if not (self.root / name).exists():
                self.write(name, "\n")
        self.git("add", "-f", "--", "tests/test_calc.py", "parts/sums.py", "parts/sums.cases.json", "parts/unlisted.py",
                 "workspace.json", "docs/records/instruction-reviews", ".gitignore", "LICENSE", "kit.lock.json")
        self.git("commit", "-q", "-m", "a test, a part and a record")
        self.tip = self.head()
        self.checks = mk.Checks(self.root)

    def register(self, text=REGISTER, commit=True):
        """Write the register; commit it, as `review mark` reads the register at HEAD."""
        self.write(defects.REGISTER, text)
        if commit:
            self.git("add", "--", defects.REGISTER)
            self.git("commit", "-q", "-m", "the register")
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
            ("fixed in abc1234: `unlisted`", False),               # a part the manifest does not use
            ("fixed in abc1234: calc.py", False),                  # a file that is not a test
            ("fixed in abc1234: `Helper` fails without it", False),   # a class under tests/ not named as a test
            ("fixed in abc1234: `ls tests`", False),               # a command from another program
            ("fixed in abc1234: the sums check", False),          # a part's name outside backticks is a word
            ("done in abc1234: the sum is right now", False),     # any disposition that claims a fix
            ("fixed", False),
            ("", False),                                          # a blank cell claims a fix too, as `state` reads it
        ]
        for disposition, passes in cases:
            with self.subTest(disposition):
                why = mk.fixed_without_check(row(disposition), self.checks)
                self.assertEqual(why is None, passes, why)
                if not passes:
                    self.assertIn("names no check that fails without the fix", why)

    def test_a_part_s_case_with_no_cases_file_does_not_count(self):
        (self.root / "parts/sums.cases.json").unlink()
        self.assertIsNotNone(mk.fixed_without_check(row("fixed: `sums#a sum of two negatives fails`"),
                                                    mk.Checks(self.root)))

    def test_an_instruction_review_record_counts_only_once_committed(self):
        self.write("docs/records/instruction-reviews/2026-12-05-b.md", "# B\n")
        disposition = "fixed: docs/records/instruction-reviews/2026-12-05-b.md"
        self.assertIsNotNone(mk.fixed_without_check(row(disposition), mk.Checks(self.root)))
        self.git("add", "--", "docs/records/instruction-reviews/2026-12-05-b.md")
        self.git("commit", "-q", "-m", "a record")
        self.assertIsNone(mk.fixed_without_check(row(disposition), mk.Checks(self.root)))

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
                     reply="row 1 | confirmed | test_add_of_two_negatives, verified\nRe-check complete",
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

    def no_home(self, disposition, dimension="code"):
        return mk.declined_without_home(row(disposition, dimension=dimension), mk.Held(self.root),
                                        defects.register(self.root))

    def test_a_decline_names_a_path_or_a_register_row(self):
        self.register()
        cases = [
            ("declined: calc.py defines the sum this way", True),
            ("declined: `tests/test_calc.py` already covers it", True),
            ("declined: calc.py:2 is right, read at the tip", True),
            ("declined: `tests/` covers it", True),
            ("declined: tracked as SEC-12", False),                # a tracker key is no home (Q133)
            ('declined: SEC-12 says "the sum is defined this way"', False),
            ("declined: tracked in issue #12", False),
            ("declined: tracked in octo/calc#12", False),
            ("declined: AES-256 is right here", False),
            ('declined: the defect register row "calc.py, sub" closed it', True),
            ('declined: as the register row "`calc.py`, `add`" says', True),
            ("declined: not a fault", False),
            ("declined: the spec defines it so; accepted by RT 2026-11-30", False),
            ("declined: nosuch/file.py defines it", False),
            ('declined: the register row "the mul row"', False),
            ("declined: ../calc.py", False),                       # outside the repository, though HEAD holds calc.py
            ("declined: the tests cover it", False),               # a word that is also a folder's name
            ("declined: (calc.py), as the spec asks", True),
            ("declined: ./calc.py's sum is right.", True),
            ("declined: .gitignore leaves it out on purpose", True),
            ("declined: LICENSE says so", True),
            ("declined: kit.lock.json holds it", True),
        ]
        for disposition, passes in cases:
            with self.subTest(disposition):
                why = self.no_home(disposition)
                self.assertEqual(why is None, passes, why)

    def test_a_file_in_a_pinned_repository_is_a_home_when_the_pinned_commit_holds_it(self):
        pinned = self.root / "src/lib"
        pinned.mkdir(parents=True)
        self.git("init", "-q", "src/lib")
        (pinned / "a.py").write_text("A = 1\n", encoding="utf-8")
        self.git("-C", "src/lib", "add", "--", "a.py")
        self.git("-C", "src/lib", "-c", "user.name=T", "-c", "user.email=t@example.com", "commit", "-q", "-m", "a")
        sha = self.git("-C", "src/lib", "rev-parse", "HEAD").strip()
        self.git("update-index", "--add", "--cacheinfo", f"160000,{sha},src/lib")
        self.git("commit", "-q", "-m", "pin")
        # Committed in the pinned repository after the pin, so its HEAD holds later.py and the pinned commit does
        # not: the case shows the pin is what is read (the review of c7ee452, row 126).
        (pinned / "later.py").write_text("B = 1\n", encoding="utf-8")
        self.git("-C", "src/lib", "add", "--", "later.py")
        self.git("-C", "src/lib", "-c", "user.name=T", "-c", "user.email=t@example.com", "commit", "-q", "-m", "later")
        for disposition, passes in (("declined: src/lib/a.py defines it so", True), ("declined: src/lib holds it", True),
                                    ("declined: src/lib/later.py holds it", False),
                                    ("declined: src/lib/nosuch.py holds it", False)):
            with self.subTest(disposition):
                self.assertEqual(self.no_home(disposition) is None, passes)
        pinned.rename(self.root / "elsewhere")                                # a pin not checked out
        self.assertIn("not checked out", self.no_home("declined: src/lib/a.py defines it so") or "")
        self.assertIsNone(self.no_home("declined: src/lib holds it"))

    def test_a_security_or_architecture_decline_s_ticket_is_its_home(self):
        self.register()
        ticket = 'declined: SEC-12 says "the key is read once at start"'
        for dimension in ("security", "architecture", "security, reopened", "architecture, reopened, reopened"):
            with self.subTest(dimension):
                self.assertIsNone(self.no_home(ticket, dimension))
                self.assertIsNone(self.no_home("declined: SEC-12, comment 4471", dimension))
                self.assertIsNotNone(self.no_home("declined: tracked as SEC-12", dimension))     # no quote, no comment
                self.assertIsNotNone(self.no_home("declined: a test key; accepted by RT 2026-11-30", dimension))
                self.assertIsNone(self.no_home("declined: calc.py holds it; accepted by RT 2026-11-30", dimension))
        for dimension in ("code", "test adequacy", "reuse"):
            with self.subTest(dimension):
                self.assertIsNotNone(self.no_home(ticket, dimension))

    def test_a_security_row_reopened_twice_still_needs_its_basis(self):
        for dimension in ("security, reopened", "security, reopened, reopened"):
            with self.subTest(dimension):
                self.assertIn("neither a tracker key nor an acceptance",
                              mk.declined_without_basis(row("declined: calc.py", dimension=dimension)) or "")

    def test_a_decline_s_path_counts_only_once_head_holds_it(self):
        self.review(REPLY)
        self.write("docs/plans/later.md", "# Later\n")              # a record path, so the tree still counts as clean
        self.settle(1, "declined: docs/plans/later.md holds it")
        self.publish()
        self.refused("row 1 is declined and names no place where the defect now lives")
        self.git("add", "--", "docs/plans/later.md")
        self.git("commit", "-q", "-m", "a plan")
        self.push()
        self.mark()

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


class RefusalAdviceTests(Lifecycle):
    """What a refusal tells the author to write passes every rule of the mark."""

    def test_the_example_acceptance_names_a_home(self):
        why = mk.declined_without_basis(row("declined: no", dimension="security"))
        example = why.split("such as: ")[1].replace("wslib/calc.py", "calc.py")
        self.assertIsNone(mk.declined_without_basis(row(example, dimension="security")))
        self.assertIsNone(mk.declined_without_home(row(example), mk.Held(self.root), defects.register(self.root)))

    def test_a_blocking_row_s_refusals_ask_for_the_home_too(self):
        self.review(REPLY.replace("should-fix", "blocker"))
        self.publish()
        self.refused("row 1 is a blocking finding this round reported", "the committed file or register row that holds it")
        self.refused("row 1 is open at a blocking severity", "the committed file or register row that holds it")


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

    def test_a_missing_row_s_refusal_quotes_a_cell_with_inner_quotes_whole(self):
        found = self.register()
        why = defects.deferred_problem(row('deferred: defect register row "docs/a.md, "The mul""'), found)
        self.assertIn('"docs/a.md, "The mul"", which is the Where cell of no row', why)

    def test_the_mark_reads_the_register_as_head_holds_it(self):
        self.review(REPLY)
        self.register()
        self.register(REGISTER.replace("`calc.py`, `add`", "`calc.py`, `mul`"), commit=False)   # left uncommitted
        self.settle(1, 'deferred: defect register row "calc.py, mul"')
        self.publish()
        self.refused("row 1 is deferred to \"calc.py, mul\", which is the Where cell of no row")

    def test_defects_check_reads_the_register_as_head_holds_it(self):
        self.review(REPLY)
        self.register()
        self.settle(1, 'deferred: defect register row "calc.py, mul"')
        changed = REGISTER.replace("`calc.py`, `add`", "`calc.py`, `mul`")
        self.register(changed, commit=False)
        lines = []
        self.assertEqual(defects.check(self.root, out=lines.append), 1)
        self.assertIn("which is the Where cell of no row", "\n".join(lines))
        self.register(changed)
        self.assertEqual(defects.check(self.root, out=lines.append), 0)

    def test_a_blank_register_row_is_not_a_row(self):
        found = self.register(REGISTER.replace("\n## Closed", "| | | | | |\n| 2026-12-05 | | x | y | open |\n\n## Closed"))
        self.assertNotIn("", found["open"])
        self.assertIsNotNone(defects.deferred_problem(row('deferred: ""'), found))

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

    def test_a_deferred_security_finding_or_blocker_needs_the_basis_a_decline_needs(self):
        """The review of c035272, row 86: a deferral asked only for an open register row, which the author's agent
        can write, where a decline of the same finding needs a ticket shown or a person's sign-off."""
        found = self.register()
        to_row = 'deferred: defect register row "calc.py, add"'
        cases = [
            (to_row, "security", False, "a deferred security finding"),
            (to_row, "architecture, reopened", False, "a deferred architecture finding"),
            (to_row, "code", True, "a deferred blocker"),
            (to_row + "; accepted by RT 2026-12-09", "security", False, None),
            (to_row + "; accepted by RT 2026-12-09", "code", True, None),
            (to_row + '; SEC-12 says "the key is read once at start"', "security", False, None),
            (to_row + "; SEC-12, comment 4471", "security", False, None),
            (to_row + "; SEC-12", "security", False, "a deferred security finding"),
            ('deferred: defect register row "docs/a.md, "The sum""; SEC-12', "security", False,
             "a deferred security finding"),                 # the register row's quoted cell is not the ticket's
            (to_row + "; accepted by RT 2026-13-40", "security", False, "is not a date"),
            ('deferred: defect register row \u201ccalc.py, add\u201d; SEC-12', "security", False,
             "names a tracker key, and shows by no quote"),  # a curly quote of the register row is not the ticket's
            (to_row + "; SEC-12", "security", False, "names a tracker key, and shows by no quote"),
            (to_row, "code", False, None),
            (to_row, "test adequacy", False, None),
            ("declined: calc.py", "security", True, None),   # a decline's basis is judged by its own rule
        ]
        for disposition, dimension, blocking, text in cases:
            with self.subTest(disposition=disposition, dimension=dimension, blocking=blocking):
                why = mk.deferred_without_basis(row(disposition, dimension=dimension), found, blocking)
                if text is None:
                    self.assertIsNone(why)
                else:
                    self.assertIn(text, why or "")

    def test_an_acceptance_inside_the_register_row_s_quoted_cell_is_no_basis(self):
        """The follow-up's review, row 10: the acceptance was looked for before the register row's quoted cell was
        taken out, so a cell that reads like one counted, though a ticket's quote there did not."""
        found = self.register(REGISTER + "| 2026-12-05 | `calc.py`, accepted by AB 2026-12-01 | x | y | open |\n")
        why = mk.deferred_without_basis(row('deferred: defect register row "`calc.py`, accepted by AB 2026-12-01"',
                                            dimension="security"), found)
        self.assertIn("a deferred security finding", why or "")

    def test_a_register_cell_that_holds_another_cell_s_quote_is_taken_out_whole(self):
        """The follow-up's review, round 2, row 44: the cells were taken out in set order, so a shorter cell inside a
        longer one could leave a piece in quotes that passed for the ticket's quote."""
        cells = ["The sum of all", 'docs/a.md, "The sum of all"']     # the shorter first, as a set may give them
        for order in (cells, cells[::-1]):
            text = defects.unquoted('deferred: defect register row "docs/a.md, "The sum of all""; SEC-12', order)
            self.assertNotIn('"', text)

    def test_the_mark_refuses_an_earlier_round_s_blocker_declined_with_no_basis(self):
        """The follow-up's review, row 5: a blocker an earlier round reported, of a dimension that needs no basis,
        was declined with none, which made the deferral's new rule a choice of word."""
        self.register()
        self.tip = self.head()
        self.review(REPLY.replace("should-fix", "blocker"))
        self.settle(1, "declined: calc.py defines the sum this way")
        self.publish()
        self.commit("calc.py", "def add(a, b):\n    return b + a\n")
        self.tip = self.head()
        self.findings_file = self.root / self.review()["findings_record"]
        self.publish()
        self.refused("row 1 is a declined code finding")
        self.settle(1, "declined: calc.py defines the sum this way; accepted by RT 2026-12-09")
        self.publish()
        self.mark()

    def test_the_mark_refuses_a_deferred_security_finding_with_no_basis(self):
        self.register()
        self.tip = self.head()
        self.review(REPLY)
        self.settle(1, 'deferred: defect register row "calc.py, add"')
        path = self.findings_file
        path.write_text(path.read_text(encoding="utf-8").replace("| 1 | code |", "| 1 | security |"), encoding="utf-8")
        self.as_collected(path)
        self.publish()
        self.refused("row 1 is a deferred security finding")
        self.settle(1, 'deferred: defect register row "calc.py, add"; accepted by RT 2026-12-09')
        self.publish()
        self.mark()

    def test_the_mark_refuses_an_earlier_round_s_blocker_deferred_with_no_basis(self):
        self.register()
        self.tip = self.head()
        self.review(REPLY.replace("should-fix", "blocker"))
        self.settle(1, 'deferred: defect register row "calc.py, add"')
        self.publish()
        self.commit("calc.py", "def add(a, b):\n    return b + a\n")
        self.tip = self.head()
        self.findings_file = self.root / self.review()["findings_record"]
        self.publish()
        self.refused("row 1 is a deferred blocker")
        self.settle(1, 'deferred: defect register row "calc.py, add"; accepted by RT 2026-12-09')
        self.publish()
        self.mark()

    def test_defects_check_reads_the_branch_s_newest_findings_record(self):
        self.review(REPLY)
        self.register()
        self.assertEqual(defects.newest_record(self.root, "work"), self.findings_file)
        for disposition, code, text in (('deferred: defect register row "calc.py, sub"', 1, "which is closed"),
                                        ('deferred: defect register row "calc.py, add"', 0,
                                         "every deferred finding names an open row"),
                                        ("deferred: to the next pull request", 1,
                                         "names no row of the defect register")):
            with self.subTest(disposition):
                lines = []
                self.settle(1, disposition)
                self.assertEqual(defects.check(self.root, out=lines.append), code)
                self.assertIn(text, "\n".join(lines))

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

    def test_a_record_with_no_completion_record_beside_it_stops_the_check(self):
        self.review(REPLY)
        self.commit("calc.py", "def add(a, b):\n    return b + a\n")       # HEAD is past the record's commit, so it wins if read
        named = self.findings_file.with_name("HEAD.md")
        named.write_text(self.findings_file.read_text(encoding="utf-8"), encoding="utf-8")
        # A record's commit comes from the completion record beside it, as the collector reads it, never from its
        # name; one with none beside it stops the check, as it stops the collector.
        with self.assertRaises(defects.DefectsError) as caught:
            defects.newest_record(self.root, "work")
        self.assertIn("HEAD.md has no completion record beside it", str(caught.exception))
        named.unlink()
        self.assertEqual(defects.newest_record(self.root, "work"), self.findings_file)

    def test_record_and_branch_edges(self):
        self.review(REPLY)
        self.register()
        self.settle(1, "deferred: to the next pull request")
        relative = self.findings_file.relative_to(self.root).as_posix()
        first, second = [], []
        self.assertEqual(defects.check(self.root, record=relative, out=first.append), 1)
        self.assertIn("names no row of the defect register", "\n".join(first))
        with self.assertRaises(defects.DefectsError) as caught:
            defects.check(self.root, record="docs/records/reviews/findings/work/000000000000.md", out=second.append)
        self.assertIn("no findings record at", str(caught.exception))
        self.git("checkout", "-q", "--detach")
        with self.assertRaises(defects.DefectsError) as caught:
            defects.check(self.root, out=second.append)
        self.assertIn("give --record", str(caught.exception))
        self.assertEqual(defects.check(self.root, record=relative, out=first.append), 1)
        self.assertEqual(second, [])

    def test_a_record_only_off_the_branch_s_history_is_not_a_pass(self):
        self.review(REPLY)
        self.settle(1, 'deferred: defect register row "calc.py, sub"')
        self.write("calc.py", "def add(a, b):\n    return b + a\n")
        self.git("add", "--", "calc.py")
        self.git("commit", "-q", "--amend", "-m", "the work, amended with another patch")
        with self.assertRaises(defects.DefectsError) as caught:
            defects.check(self.root, out=quiet)
        self.assertIn("give --record", str(caught.exception))

    def test_a_record_at_a_commit_amended_with_the_same_patch_is_read(self):
        """As the collector places it: by its patch id, at the commit that replaced its own."""
        self.review(REPLY)
        self.settle(1, 'deferred: defect register row "calc.py, sub"')
        self.git("commit", "-q", "--amend", "-m", "the same work, amended")
        lines = []
        self.assertEqual(defects.check(self.root, out=lines.append), 1)
        self.assertIn("there is no defect register", "\n".join(lines))

    def test_an_amended_newest_record_is_not_passed_over_for_an_earlier_one(self):
        """The review of c7ee452, rows 106, 108 and 130: with two rounds, an amend of the newest reviewed commit left
        the earlier round's record on HEAD's history, and the check read that one without a word and exited 0."""
        self.register()
        self.tip = self.head()
        self.review(REPLY)
        self.settle(1, 'deferred: defect register row "calc.py, add"')
        self.publish()
        self.commit("calc.py", "def add(a, b):\n    return b + a\n")
        self.tip = self.head()
        self.session(values=self.values(base=self.git("rev-parse", "HEAD~2").strip()), reply=REPLY)
        later = self.root / self.collect()["findings_record"]
        self.settle(2, 'deferred: defect register row "calc.py, sub"', later)
        self.assertEqual(defects.check(self.root, out=quiet), 1)
        self.write("calc.py", "def add(a, b):\n    return a + b + 0\n")
        self.git("add", "--", "calc.py")
        self.git("commit", "-q", "--amend", "-m", "the second round's work, amended")
        with self.assertRaises(defects.DefectsError) as caught:
            defects.check(self.root, out=quiet)
        self.assertIn("give --record", str(caught.exception))
        self.assertIn(later.relative_to(self.root).as_posix(), str(caught.exception))

    def test_a_branch_stacked_on_another_reads_the_record_its_history_holds(self):
        """The follow-up's review, row 34: a branch made from another branch, with no record of its own, holds that
        branch's reviewed commit after its merge base with main, so that record's deferrals are its own to keep."""
        self.register()
        self.tip = self.head()
        self.review(REPLY)
        self.settle(1, 'deferred: defect register row "calc.py, sub"')
        self.records()
        self.git("checkout", "-q", "-b", "stacked")
        self.assertEqual(defects.newest_record(self.root, "stacked"), self.findings_file)
        lines = []
        self.assertEqual(defects.check(self.root, out=lines.append), 1)
        self.assertIn("which is closed", "\n".join(lines))

    def test_a_repository_with_no_main_asks_for_the_record(self):
        """The follow-up's review, row 41: with neither main nor origin/main, the check passed on the collector's
        remedy, --base, which it does not take."""
        self.review(REPLY)
        self.git("update-ref", "-d", "refs/remotes/origin/main")
        self.git("branch", "-D", "main")
        with self.assertRaises(defects.DefectsError) as caught:
            defects.newest_record(self.root, "work")
        self.assertIn("give --record with the record to read", str(caught.exception))
        self.assertIn("takes neither --base nor --carry", str(caught.exception))

    def test_a_renamed_branch_s_record_is_read(self):
        """The review of c7ee452, row 131: after `git branch -m`, the check looked only in the new name's folder,
        found nothing and exited 0."""
        self.register()
        self.tip = self.head()
        self.review(REPLY)
        self.settle(1, 'deferred: defect register row "calc.py, sub"')
        self.records()
        self.git("branch", "-m", "work", "renamed")
        lines = []
        self.assertEqual(defects.check(self.root, out=lines.append), 1)
        self.assertIn("which is closed", "\n".join(lines))

    def test_a_file_that_is_no_findings_record_or_holds_a_broken_row_is_not_a_pass(self):
        self.review(REPLY)
        self.register()
        with self.assertRaises(defects.DefectsError) as caught:
            defects.check(self.root, record="calc.py", out=quiet)
        self.assertIn("is not a findings record", str(caught.exception))
        self.settle(1, "deferred: to a | b")
        with self.assertRaises(defects.DefectsError) as caught:
            defects.check(self.root, out=quiet)
        self.assertIn("row 1", str(caught.exception))

    def test_a_control_character_in_a_disposition_is_not_printed(self):
        self.review(REPLY)
        self.register()
        self.settle(1, 'deferred: defect register row "calc \x1b[2J mul"')
        lines = []
        self.assertEqual(defects.check(self.root, out=lines.append), 1)
        self.assertIn("calc ?[2J mul", "\n".join(lines))
        self.assertNotIn("\x1b", "\n".join(lines))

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
        self.git("checkout", "-q", "--detach")
        done = subprocess.run([sys.executable, str(ROOT / "ws.py"), "--root", str(self.root), "defects", "check"],
                              capture_output=True, text=True)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn("defects: the working copy is on no branch", done.stderr)
        done = subprocess.run([sys.executable, str(ROOT / "ws.py"), "--root", str(self.root), "defects", "check",
                               "--record", self.findings_file.relative_to(self.root).as_posix()],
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

    def test_the_round_s_own_rows_count_a_reopened_one_and_should_fix_follows_blocker(self):
        rows = [["1", "code", "nit", "k", "a", "carried nit", "e", "fixed: test_x"],
                ["2", "code", "blocker", "k", "a", "carried blocker", "e", "fixed: test_x"],
                ["3", "code, reopened", "nit", "k", "a", "reopened nit", "e", "open"],
                ["4", "code", "should-fix", "k", "a", "new should-fix", "e", "open"],
                ["5", "code", "blocker", "k", "a", "new blocker", "e", "open"],
                ["6", "security", "nit", "k", "a", "security nit", "e", "open"],
                ["7", "code", "nit", "k", "a", "code nit", "e", "open"],
                ["8", "code", "nit", "k", "a", "second code nit", "e", "open"]]
        completion = {"dimensions": [{"label": "code", "rows": [4, 5, 7, 8]}, {"label": "security", "rows": [6]}],
                      "rechecked": [{"row": 1, "new_row": 3}]}
        for label in ("code, reopened", "code, reopened, reopened"):
            with self.subTest(label):
                rows[2][1] = label
                listed, left = c.shown(rows, completion)
                self.assertEqual([r[5] for r in listed], ["new blocker", "new should-fix", "code nit", "security nit",
                                                          "second code nit", "reopened nit"])
                self.assertEqual(left, [])

    def test_a_reopened_row_is_shown_at_the_grade_the_mark_gives_it(self):
        rows = [["1", "code", "nit", "k", "a", "first", "e", "fixed: test_x"],
                ["2", "code", "blocker", "k", "a", "the same", "e", "duplicate of row 1"],
                ["3", "code, reopened", "nit", "k", "a", "first", "e", "fixed: test_x"],
                ["4", "code, reopened, reopened", "nit", "k", "a", "first", "e", "open"],
                ["5", "code", "should-fix", "k", "a", "new", "e", "open"]]
        this_round = {"dimensions": [{"label": "code", "rows": [5]}], "rechecked": [{"row": 3, "new_row": 4}]}
        self.assertEqual([(r[0], r[2]) for r in c.shown(rows, this_round, [(1, 3)])[0]],
                         [("4", "nit, counted as blocker"), ("5", "should-fix")])
        self.assertEqual([r[0] for r in c.shown(rows[:3] + rows[4:], {
            "dimensions": [{"label": "code", "rows": [5]}], "rechecked": [{"row": 1, "new_row": 3}]})[0]], ["3", "5"])

    def test_six_nits_leave_one_and_say_so_in_the_singular(self):
        reply = ("| # | Severity | Kind | Where | Finding | Evidence |\n|---|---|---|---|---|---|\n"
                 + "".join(f"| {n} | nit | obvious-fix | calc.py:{n} | nit {n} | read, verified |\n" for n in range(1, 7))
                 + "\nFindings: 6\nDimension complete: {dimension}")
        self.session(reply=reply)
        lines = []
        c.report(self.collect(), out=lines.append, root=self.root)
        self.assertEqual(sum(1 for line in lines if line.startswith("  row ")), 5)
        self.assertIn("  1 more nit, not shown: row 6, in the findings record.", lines)

    def test_exactly_five_nits_are_all_shown_with_no_count(self):
        reply = ("| # | Severity | Kind | Where | Finding | Evidence |\n|---|---|---|---|---|---|\n"
                 + "".join(f"| {n} | nit | obvious-fix | calc.py:{n} | nit {n} | read, verified |\n" for n in range(1, 6))
                 + "\nFindings: 5\nDimension complete: {dimension}")
        self.session(reply=reply)
        lines = []
        c.report(self.collect(), out=lines.append, root=self.root)
        self.assertEqual(sum(1 for line in lines if line.startswith("  row ")), 5)
        self.assertFalse(any("not shown" in line for line in lines))

    def test_a_control_character_in_a_finding_is_not_printed(self):
        for character in "\x1b\x7f\x9b\u202e\u2066\u200b":       # escape, DEL, one-byte CSI, bidi controls, zero width
            with self.subTest(ascii(character)):
                self.assertEqual(c._printable(f"nit {character}[2J one\ttab"), "nit ?[2J one\ttab")
        self.session(reply=TWO_NITS.replace("security nit one", "nit \x1b[2J one"))
        lines = []
        c.report(self.collect(), out=lines.append, root=self.root)
        self.assertFalse(any("\x1b" in line for line in lines))
        self.assertTrue(any("nit ?[2J one" in line for line in lines))

    def test_a_control_character_in_why_a_dimension_is_not_complete_is_not_printed(self):
        self.session(reply=TWO_NITS.replace("| 2 | nit", "| \x1b[2J two | nit"))
        lines = []
        c.report(self.collect(), out=lines.append, root=self.root)
        self.assertTrue(any("not complete" in line and "?[2J two" in line for line in lines), lines)
        self.assertFalse(any("\x1b" in line for line in lines))

    def test_the_collect_command_prints_the_findings(self):
        from wslib import review as r
        self.session(reply=NITS)
        completion = self.collect()
        args = argparse.Namespace(review_command="collect", base=None, tip=None, branch=None, carry=None)
        printed = io.StringIO()
        with unittest.mock.patch.object(c, "collect", return_value=completion), contextlib.redirect_stdout(printed):
            r.command(self.root, args)
        self.assertIn("Findings this round, blocking first:", printed.getvalue())
        self.assertIn("3 more nits, not shown", printed.getvalue())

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
                                     ({}, io.StringIO(), "standard input is not a terminal")):
            with self.subTest(text):
                with self.assertRaises(mk.MarkError) as caught:
                    mk.accept(self.root, out=quiet, stdin=stdin, environ=environ)
                self.assertIn(text, str(caught.exception))

    def test_the_command_refuses_in_an_agent_s_session(self):
        done = subprocess.run([sys.executable, str(ROOT / "ws.py"), "--root", str(self.root), "review", "accept"],
                              capture_output=True, text=True, env=dict(os.environ, CLAUDECODE="1"),
                              stdin=subprocess.DEVNULL)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn("a person accepts a rebased mark from a terminal", done.stderr)


if __name__ == "__main__":
    unittest.main()
