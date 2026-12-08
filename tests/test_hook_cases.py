"""The hook case runner, tests/hook_cases.py (M3 slice C2, criterion 28). CI runs the runner itself as a step of
its own on all three systems, which prints every hook's time; these tests hold its rules.
Run: python3 -m unittest tests.test_hook_cases -b"""
import contextlib
import io
import json
import pathlib
import sys
import tempfile
import unittest
import unittest.mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import hook_cases  # noqa: E402
from wslib import parts as partlib  # noqa: E402


class BudgetTests(unittest.TestCase):
    def test_a_before_tool_hook_and_the_three_rows_fail_over_200_milliseconds_on_linux(self):
        for row in ("before-shell", "before-edit", "before-handoff", "after-edit", "git push", "gh write", "pr create"):
            with self.subTest(row):
                self.assertEqual(hook_cases.budget_verdict(row, 0.199, "linux"), "ok")
                self.assertEqual(hook_cases.budget_verdict(row, 0.201, "linux"), "over")

    def test_session_start_gets_2_seconds_and_stop_20(self):
        self.assertEqual(hook_cases.budget_verdict("session-start", 1.9, "linux"), "ok")
        self.assertEqual(hook_cases.budget_verdict("session-start", 2.1, "linux"), "over")
        self.assertEqual(hook_cases.budget_verdict("stop", 19.0, "linux"), "ok")
        self.assertEqual(hook_cases.budget_verdict("stop", 21.0, "linux"), "over")

    def test_macos_and_windows_report_and_do_not_fail(self):
        # CI's macOS runner, about twice as slow as a laptop, put the pr create row at 209 ms on noise alone.
        for platform in ("darwin", "win32"):
            with self.subTest(platform):
                self.assertEqual(hook_cases.budget_verdict("pr create", 0.209, platform), "report")
                self.assertEqual(hook_cases.budget_verdict("stop", 21.0, platform), "report")
                self.assertEqual(hook_cases.budget_verdict("before-shell", 0.1, platform), "ok")

    def test_the_platform_defaults_to_this_system(self):
        expected = "over" if sys.platform.startswith("linux") else "report"
        self.assertEqual(hook_cases.budget_verdict("before-shell", 0.9), expected)

    def summary(self, platform):
        """main's exit code and output on one fast case, with every budget set below what any call takes."""
        out = io.StringIO()
        with unittest.mock.patch.dict(hook_cases.BUDGETS, {row: 0.000001 for row in hook_cases.BUDGETS}), \
                contextlib.redirect_stdout(out):
            code = hook_cases.main(["-k", "a task that names no tier is refused"], platform=platform)
        return code, out.getvalue()

    def test_main_fails_an_over_budget_row_on_linux_and_reports_it_on_macos_and_windows(self):
        code, out = self.summary("linux")
        self.assertEqual(code, 1)
        self.assertIn("FAIL  before-handoff: median", out)
        self.assertIn("median ms", out, "the timing table went past the redirect, to the console")
        self.assertTrue(out.rstrip().endswith("1 of 1 cases pass"), out)
        for platform, name in (("darwin", "macOS"), ("win32", "Windows")):
            with self.subTest(platform):
                code, out = self.summary(platform)
                self.assertEqual(code, 0)
                self.assertNotIn("FAIL", out)
                self.assertTrue(out.rstrip().endswith(
                    f"1 of 1 cases pass; {name}: times are reported, not held to the budget"), out)

    def test_a_row_with_no_budget_is_printed_only(self):
        self.assertEqual(hook_cases.budget_verdict("session-end", 5.0, "linux"), "report")


class CaseFileTests(unittest.TestCase):
    def test_every_event_the_engine_knows_and_both_rows_have_a_case(self):
        self.assertEqual(hook_cases.missing_events(hook_cases.load_cases()), [])

    def test_a_missing_event_or_row_is_named(self):
        cases = hook_cases.load_cases()
        del cases["before-handoff"]
        cases["before-shell"] = [c for c in cases["before-shell"] if c.get("row") != "gh write"]
        self.assertEqual(hook_cases.missing_events(cases), ["before-handoff", "gh write"])

    def test_the_seeded_leases_use_a_live_and_a_dead_process(self):
        pids = {c["setup"]["lease"]["pid"] for listed in hook_cases.load_cases().values() for c in listed
                if "lease" in c.get("setup", {})}
        self.assertLessEqual({"live", "dead"}, pids)

    def malformed(self, event, case):
        with tempfile.TemporaryDirectory() as folder:
            (pathlib.Path(folder) / f"{event}.json").write_text(json.dumps([case]), encoding="utf-8")
            with self.assertRaises(hook_cases.CaseError) as raised:
                hook_cases.load_cases(folder)
            return str(raised.exception)

    def test_a_malformed_case_is_refused(self):
        good = {"name": "n", "tool": "claude-code", "payload": {}, "exit": 0}
        self.assertIn("local remote", self.malformed("session-start", good))
        self.assertIn("unknown key", self.malformed("before-shell", dict(good, expect=0)))
        self.assertIn('"row"', self.malformed("before-edit", dict(good, row="git push")))
        self.assertIn("live", self.malformed("before-edit", dict(good, setup={"lease": {"session": "s", "pid": 7}})))
        self.assertIn("not an event", self.malformed("before-everything", good))


class RunnerTests(unittest.TestCase):
    """Real calls through the launcher, in scratch repositories."""

    def run_cases(self, cases):
        out = io.StringIO()
        failures, rows = hook_cases.run(cases, out=out, repeat=1)
        return failures, rows, out.getvalue()

    def lease_case(self, pid):
        return next(c for c in hook_cases.load_cases()["before-edit"]
                    if c.get("setup", {}).get("lease", {}).get("pid") == pid and "README.md" in c["setup"].get("files", {}))

    def test_a_live_holder_refuses_and_a_dead_one_is_taken_over(self):
        failures, rows, table = self.run_cases({"before-edit": [self.lease_case("live"), self.lease_case("dead")]})
        self.assertEqual(failures, [])
        self.assertEqual(rows["before-edit"][0], 2)
        self.assertIn("before-edit", table)

    def test_a_case_whose_expectation_is_wrong_fails(self):
        live = self.lease_case("live")
        wrong = [dict(live, name="wrong exit", exit=0), dict(live, name="wrong holder", lease_after="me"),
                 dict(live, name="wrong text", output=["no such text"])]
        failures, _, _ = self.run_cases({"before-edit": wrong})
        self.assertEqual(len(failures), 3, failures)
        self.assertIn("exit 2, expected 0", failures[0])
        self.assertIn("held by 'other'", failures[1])
        self.assertIn("lacks 'no such text'", failures[2])

    def test_the_call_is_the_wiring_the_tool_runs(self):
        for tool in ("claude-code", "codex"):
            for event in partlib.EVENTS:
                with self.subTest(tool=tool, event=event):
                    command = hook_cases.wiring(ROOT, tool, event)
                    self.assertIn(f"wslib/launch.sh\" hook {event} --tool {tool}", command)


if __name__ == "__main__":
    unittest.main()
