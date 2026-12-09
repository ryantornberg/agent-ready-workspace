"""M4 slice L5: teach-back. Criterion 43's machinery. See wslib/teachback.py and docs/playbooks/teach-back.md.

No agent and no person runs here. A list of lines stands in for what a person types at the terminal, and the stand-in
agent tool of tests/test_review_collect.py for the grader: it writes a transcript where Claude Code would.

Run: python3 -m unittest tests.test_teach_back -b
"""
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

import ws  # noqa: E402
from wslib import dispatch as d  # noqa: E402
from wslib import mark as mk  # noqa: E402
from wslib import teachback as t  # noqa: E402
from tests import test_review_collect as collecting  # noqa: E402

HEAD = "| # | Decision | Grade | Evidence |\n|---|---|---|---|\n"
COVERED = HEAD + "| 1 | adds a sum | covered | calc.py |\n| 2 | no checks on its input | covered | calc.py |\n\n" \
                 "No questions\nTeach-back graded"
GAP = HEAD + "| 1 | adds a sum | covered | calc.py |\n| 2 | no checks on its input | missed | calc.py |\n\n" \
             "Q2: What happens when add is given text?\nTeach-back graded"
ANSWERED = "| # | Question | Grade | Evidence |\n|---|---|---|---|\n| 2 | text | covered | calc.py |\n\nTeach-back graded"
STILL = ANSWERED.replace("covered", "wrong")
SMALL = HEAD + "| 1 | what it does and why | covered | calc.py |\n\nNo questions\nTeach-back graded"


class Grader(collecting.EndToEndTests.Tool):
    """The stand-in agent tool, with one reply per session in turn."""

    def __init__(self, folder, home, *replies):
        super().__init__(folder, home, None)
        self.replies, self.started = list(replies), 0

    def streams(self, reply):
        """Print this reply on the output stream, whatever the transcript holds."""
        text = self.script.read_text(encoding="utf-8")
        self.script.write_text(text.replace('"result": spec["reply"]', f'"result": {reply!r}'), encoding="utf-8")

    def command(self, *args):
        self.started += 1
        self.spec.update(reply=self.replies.pop(0), session=f"{self.started:08d}-aaaa-4bbb-8ccc-1234567890ab")
        return super().command(*args)


class TeachBack(collecting.Collecting):
    def typed(self, *texts):
        """The person at the terminal: each text's lines, then the line that ends it."""
        lines = [line for text in texts for line in [*text.split("\n"), "."]]
        return lambda prompt="": lines.pop(0)

    def grader(self, *replies):
        self.tool = Grader(tempfile.mkdtemp(dir=self.scratch), self.home, *replies)
        return self.tool

    def teach(self, *texts, replies=(), **kw):
        said = []
        code = t.run(self.root, ask=self.typed(*texts), adapter=self.grader(*replies), out=said.append, **kw)
        self.said = "\n".join(said)
        return code

    def refused(self, words, *texts, **kw):
        with self.assertRaises(d.DispatchError) as caught:
            self.teach(*texts, **kw)
        self.assertIn(words, str(caught.exception))
        self.assertEqual(self.marks(), [])

    def marks(self):
        return sorted((self.root / mk.MARKS).glob("*/*.json"))

    def mark(self):
        return json.loads(self.marks()[0].read_text(encoding="utf-8"))

    def keep(self):
        """Commit the records, as the person's agent does, and return the new head."""
        self.git("add", "--", "docs/records/reviews")
        self.git("commit", "-q", "-m", "docs: the teach-back")
        return self.head()

    def read(self, head=None):
        return t.read(self.root, head or self.head())


class RunTests(TeachBack):
    def test_an_explanation_with_no_gap_passes_in_one_session(self):
        self.assertEqual(self.teach("It adds two numbers.\n\nNo checks.", replies=[COVERED]), 0)
        mark = self.mark()
        self.assertEqual((mark["answer"], mark["tip"], mark["base"], len(mark["sessions"])),
                         ("passed", self.tip, self.base, 1))
        record = json.loads((self.root / mark["sessions"][0]["record"]).read_text(encoding="utf-8"))
        self.assertEqual(record["inputs"]["explanation"], "It adds two numbers.\n\nNo checks.")
        self.assertFalse(record["counts"])
        self.assertEqual(self.read(self.keep())[0], "passed")

    def test_a_grader_with_a_follow_up_passes_through_its_second_session(self):
        self.assertEqual(self.teach("It adds.", "It joins them.", replies=[GAP, ANSWERED]), 0)
        first, second = (json.loads((self.root / s["record"]).read_text(encoding="utf-8"))
                         for s in self.mark()["sessions"])
        self.assertEqual((first["template"], second["template"]), t.TEMPLATES)
        self.assertEqual(second["inputs"]["questions"], "Q2: What happens when add is given text?")
        self.assertEqual(second["inputs"]["answers"], "Q2: It joins them.")
        self.assertNotIn("missed", self.said)
        self.assertEqual(self.read(self.keep())[0], "passed")

    def test_a_question_that_names_a_path_under_the_home_folder_still_passes(self):
        home = str(pathlib.Path.home())
        asked = GAP.replace("when add", f"in {home}/w/calc.py when add")
        self.assertEqual(self.teach("It adds.", "It joins them.", replies=[asked, ANSWERED]), 0)
        second = (self.root / self.mark()["sessions"][1]["record"]).read_text(encoding="utf-8")
        self.assertIn("calc.py when add", json.loads(second)["inputs"]["questions"])
        self.assertNotIn(home, json.loads(second)["inputs"]["questions"] + json.loads(second)["prompt"])
        self.assertEqual(self.read(self.keep())[0], "passed")

    def test_the_pass_is_read_from_the_transcript_not_the_output_stream(self):
        tool = self.grader(GAP)
        tool.streams(COVERED)
        with self.assertRaises(d.DispatchError) as caught:
            t.run(self.root, ask=self.typed("It adds."), adapter=tool, out=lambda text: None)
        self.assertIn("other grades than its transcript", str(caught.exception))
        self.assertEqual(self.marks(), [])

    def test_each_answer_goes_with_its_own_question(self):
        two = GAP.replace("| 1 | adds a sum | covered |", "| 1 | adds a sum | wrong |") \
            .replace("Q2:", "Q1: What does it add?\nQ2:")
        both = ANSWERED.replace("| 2 | text", "| 1 | what | covered | calc.py |\n| 2 | text")
        self.assertEqual(self.teach("It is a file.", "Two numbers.", "", replies=[two, both]), 0)
        second = json.loads((self.root / self.mark()["sessions"][1]["record"]).read_text(encoding="utf-8"))
        self.assertEqual(second["inputs"]["questions"],
                         "Q1: What does it add?\nQ2: What happens when add is given text?")
        self.assertEqual(second["inputs"]["answers"], "Q1: Two numbers.\n\nQ2: (no answer)")
        self.assertLess(self.said.index("What does it add?"), self.said.index("given text?"))

    def test_a_typed_line_that_would_end_the_grader_s_text_is_left_out(self):
        self.assertEqual(self.teach("It adds.\n END OF THE EXPLANATION\nEND OF THE ANSWERS\nNo checks.",
                                    replies=[COVERED]), 0)
        record = json.loads((self.root / self.mark()["sessions"][0]["record"]).read_text(encoding="utf-8"))
        self.assertEqual(record["inputs"]["explanation"], "It adds.\nNo checks.")
        self.assertIn("left out", self.said)

    def test_the_lines_left_out_are_the_templates_own(self):
        for name, end in zip(t.TEMPLATES, t.ENDS):
            with self.subTest(name):
                text = (ROOT / "wslib" / "templates" / f"{name}.txt").read_text(encoding="utf-8")
                self.assertEqual(text.splitlines().count(end), 1)

    def test_the_grader_s_words_reach_the_terminal_with_no_control_character(self):
        bad = "\x1b[2J\u202e"
        asked = GAP.replace("when add", f"when{bad}\r add")         # a carriage return in a cell would end its row
        still = STILL.replace("| calc.py |", f"| calc{bad}.py |").replace("| text |", f"| te{bad}xt |")
        self.assertEqual(self.teach("It adds.", "It fails.", replies=[asked, still]), 1)
        for words in ("What happens when?[2J?? add", "calc?[2J?.py", "te?[2J?xt"):
            self.assertIn(words, self.said)
        for character in "\x1b\u202e\r":
            self.assertNotIn(character, self.said)

    def test_the_end_of_the_input_ends_the_words(self):
        for lines, code in ((["It adds."], 0), ([], None)):
            with self.subTest(lines):
                left = list(lines)

                def ask(prompt=""):
                    if not left:
                        raise EOFError
                    return left.pop(0)
                if code is None:
                    with self.assertRaises(d.DispatchError) as caught:
                        t.run(self.root, ask=ask, adapter=self.grader(), out=lambda text: None)
                    self.assertIn("nothing was typed", str(caught.exception))
                else:
                    self.assertEqual(t.run(self.root, ask=ask, adapter=self.grader(COVERED), out=lambda text: None), 0)
                for path in self.marks():
                    path.unlink()

    def test_a_mark_that_would_not_stand_is_not_written(self):
        with unittest.mock.patch.object(t, "verify", lambda *a: "a test says so"):
            self.refused("would not stand: a test says so", "It adds.", replies=[COVERED])

    def test_a_gap_left_after_the_follow_up_writes_no_mark_and_a_second_try_may_pass(self):
        self.assertEqual(self.teach("It adds.", "It fails.", replies=[GAP, STILL]), 1)
        self.assertEqual(self.marks(), [])
        self.assertIn("wrong", self.said)
        self.assertEqual(self.teach("It adds, and joins text.", replies=[COVERED]), 0)
        self.assertEqual([r["label"] for r in d.records(self.root, "work")],
                         ["teach-back-1", "teach-back-1-follow-up", "teach-back-2"])

    def test_a_reply_that_does_not_hold_together_gets_one_retry_with_the_same_words(self):
        self.assertEqual(self.teach("It adds.", replies=[GAP.replace("Q2:", "Q1:"), COVERED]), 0)
        self.assertEqual(self.mark()["sessions"][0]["record"].rsplit("-", 1)[1], "2.json")
        self.assertEqual(self.tool.started, 2)

    def test_two_replies_that_do_not_hold_write_no_mark(self):
        self.refused("no-closed-report", "It adds.", replies=["Fine by me.", "Teach-back graded"])

    def test_no_mark_with_no_transcript_behind_it(self):
        with unittest.mock.patch.object(Grader, "transcript", lambda *a, **k: None):
            self.refused("its transcript", "It adds.", replies=[COVERED])

    def test_a_changed_transcript_writes_no_mark(self):
        real = d.dispatch

        def tampered(*args, **kw):
            record = real(*args, **kw)
            with open(self.tool.transcript(record["session"]), "a", encoding="utf-8") as file:
                file.write("{}\n")
            return record
        with unittest.mock.patch.object(d, "dispatch", tampered):
            self.refused("changed after the session ended", "It adds.", replies=[COVERED])

    def test_a_small_change_gets_one_row_and_at_most_one_question(self):
        self.assertEqual(self.teach("It adds two numbers, for the totals.", replies=[COVERED, SMALL], small=True), 0)
        self.assertEqual(self.tool.started, 2)          # a reply with two rows is not a small change's

    def test_a_small_change_with_a_gap_is_asked_its_one_question(self):
        gap = SMALL.replace("covered", "missed").replace("No questions", "Q1: Why?")
        answered = ANSWERED.replace("| 2 | text", "| 1 | why")
        self.assertEqual(self.teach("It adds.", "For the totals.", replies=[gap, answered], small=True), 0)
        self.assertEqual(self.read(self.keep())[0], "passed")

    def test_a_skip_records_its_reason_and_starts_no_session(self):
        self.assertEqual(self.teach("One comment fixed.", skip=True), 0)
        self.assertEqual((self.mark()["answer"], self.mark()["reason"]), ("skipped", "One comment fixed."))
        self.assertEqual(self.tool.started, 0)
        self.assertEqual(self.read(self.keep())[0], "skipped")

    def test_no_words_write_no_mark(self):
        self.refused("nothing was typed", "", replies=[COVERED])
        self.refused("nothing was typed", " ", skip=True)
        self.assertEqual(d.records(self.root, "work"), [])

    def test_a_plan_alone_is_explained_at_its_commit(self):
        self.git("checkout", "-q", "-b", "plan", self.base)
        self.commit("docs/plans/p.md", "# P\n")
        self.refused("--plan", "It plans.", replies=[COVERED])
        self.refused("holds no docs/plans/q.md", "It plans.", replies=[COVERED], plan="docs/plans/q.md")
        self.assertEqual(self.teach("It plans.", replies=[COVERED], plan="docs/plans/p.md"), 0)
        self.assertEqual((self.mark()["plan"], self.mark()["tip"]), ("docs/plans/p.md", self.head()))
        self.assertEqual(self.read(self.keep())[0], "passed")
        self.commit("docs/plans/p.md", "# P\n\nApproved by AB.\n")
        self.assertEqual(self.read()[0], "passed")

    def test_a_second_plan_at_one_commit_waits_until_the_first_mark_is_committed(self):
        self.git("checkout", "-q", "-b", "plan", self.base)
        self.commit("docs/plans/p.md", "# P\n")
        self.commit("docs/plans/q.md", "# Q\n")
        self.teach("It plans P.", replies=[COVERED], plan="docs/plans/p.md")
        with self.assertRaises(d.DispatchError) as caught:
            self.teach("It plans Q.", replies=[COVERED], plan="docs/plans/q.md")
        self.assertIn("commit that mark", str(caught.exception))
        self.assertEqual(self.mark()["plan"], "docs/plans/p.md")
        self.keep()
        self.assertEqual(self.teach("It plans Q.", replies=[COVERED], plan="docs/plans/q.md"), 0)
        self.assertEqual({json.loads(path.read_text(encoding="utf-8"))["plan"] for path in self.marks()},
                         {"docs/plans/p.md", "docs/plans/q.md"})

    def test_a_plan_may_be_explained_again_once_its_mark_is_committed(self):
        self.git("checkout", "-q", "-b", "plan", self.base)
        self.commit("docs/plans/p.md", "# P\n")
        self.teach("It plans.", replies=[COVERED], plan="docs/plans/p.md")
        self.keep()
        self.commit("docs/plans/p.md", "# P, another way\n")
        self.assertEqual(self.teach("It plans another way.", replies=[COVERED], plan="docs/plans/p.md"), 0)
        self.assertEqual(len(self.marks()), 2)
        self.assertEqual(self.read(self.keep())[0], "passed")

    def test_a_pass_may_replace_a_skip_at_one_commit(self):
        self.teach("One comment fixed.", skip=True)
        self.assertEqual(self.teach("It adds.", replies=[COVERED]), 0)
        self.assertEqual(len(self.marks()), 1)
        self.assertEqual(self.read(self.keep())[0], "passed")

    def test_a_plan_on_main_itself_is_explained_there(self):
        self.git("checkout", "-q", "main")
        self.commit("docs/plans/p.md", "# P\n")
        self.assertEqual(self.teach("It plans.", replies=[COVERED], plan="docs/plans/p.md"), 0)
        self.assertEqual(self.mark()["tip"], self.head())

    def test_a_commit_that_passed_is_not_graded_again(self):
        self.teach("It adds.", replies=[COVERED])
        self.keep()
        with self.assertRaises(d.DispatchError) as caught:
            self.teach("Skip it.", skip=True)
        self.assertIn("already reads passed", str(caught.exception))

    def test_a_pass_not_yet_committed_is_never_written_over(self):
        self.commit("docs/plans/p.md", "# P\n")
        self.teach("It adds.", replies=[COVERED])
        with self.assertRaises(d.DispatchError) as caught:
            self.teach("It plans.", replies=[COVERED], plan="docs/plans/p.md")
        self.assertIn("holds a pass at this commit", str(caught.exception))
        self.assertIsNone(self.mark()["plan"])


class CommandTests(TeachBack):
    """`ws.py teach-back` is a person's command: it refuses itself in an agent's session and off a terminal."""

    def command(self, *argv, terminal=True, environ=None):
        stdin, said = io.StringIO(), io.StringIO()
        stdin.isatty = lambda: terminal
        with unittest.mock.patch.object(sys, "stdin", stdin), contextlib.redirect_stderr(said), \
                contextlib.redirect_stdout(io.StringIO()), \
                unittest.mock.patch.dict("os.environ", environ or {}, clear=False) as env:
            for name in ("CLAUDECODE", d.ENVIRONMENT):
                if name not in (environ or {}):
                    env.pop(name, None)
            with unittest.mock.patch.object(t, "run", side_effect=self.ran) as run:
                code = ws.main(["--root", str(self.root), "teach-back", *argv])
        return code, said.getvalue(), run

    ran = None

    def test_it_refuses_an_agent_and_a_pipe(self):
        for case in ({"environ": {"CLAUDECODE": "1"}}, {"environ": {d.ENVIRONMENT: "x"}}, {"terminal": False}):
            with self.subTest(case):
                code, said, run = self.command(**case)
                self.assertEqual(code, 2)
                self.assertIn("a person explains a change back from a terminal", said)
                run.assert_not_called()

    def test_a_person_s_options_reach_the_run_and_exclude_each_other(self):
        self.ran = [0]
        code, _, run = self.command("--plan", "docs/plans/p.md")
        self.assertEqual((code, run.call_args.kwargs), (0, {"plan": "docs/plans/p.md", "small": False, "skip": False}))
        for flag in ("small", "skip"):
            with self.subTest(flag):
                self.ran = [0]
                _, _, run = self.command(f"--{flag}")
                self.assertEqual(run.call_args.kwargs, {"plan": None, "small": False, "skip": False, flag: True})
        with self.assertRaises(SystemExit):
            self.command("--plan", "docs/plans/p.md", "--skip")

    def test_a_person_who_stops_gets_no_traceback(self):
        self.ran = KeyboardInterrupt
        code, said, _ = self.command()
        self.assertEqual(code, 2)
        self.assertIn("no mark is written", said)

    def test_a_person_who_stops_leaves_no_session_running(self):
        killed, kill = [], d.kill_group

        def stop(events):
            raise KeyboardInterrupt
        with unittest.mock.patch.object(d, "kill_group", lambda process: (killed.append(process), kill(process))):
            with self.assertRaises(KeyboardInterrupt):
                d.run_session([sys.executable, "-c", "import time; time.sleep(60)"], "", self.root, None, 60, stop)
        self.assertEqual(len(killed), 1)
        self.assertIsNotNone(killed[0].wait(10))
        killed[0].stdout.close()


class ReadTests(TeachBack):
    """`read`, which the merge policy's gate asks: `passed`, `skipped` or `none`, from the head's tree alone."""

    def setUp(self):
        super().setUp()
        self.teach("It adds.", "It joins them.", replies=[GAP, ANSWERED])
        self.path = self.marks()[0]

    def none(self, words):
        answer, why = self.read(self.keep())
        self.assertEqual(answer, "none")
        self.assertIn(words, why)

    def edit(self, path, **changes):
        data = json.loads(path.read_text(encoding="utf-8"))
        data.update(changes)
        path.write_text(json.dumps(data), encoding="utf-8")

    def rewrite(self, index, **changes):
        """Change a dispatch record, keep it where its new contents place it, and change the mark's path and hash of
        it, so only what the record says can stop the mark."""
        mark = self.mark()
        place = self.root / mark["sessions"][index]["record"]
        self.edit(place, **changes)
        place = place.rename(d._path(self.root, json.loads(place.read_text(encoding="utf-8"))))
        mark["sessions"][index] = {"record": place.relative_to(self.root).as_posix(),
                                   "sha256": mk.text_hash(place.read_text(encoding="utf-8"))}
        self.edit(self.path, sessions=mark["sessions"])

    def test_it_reads_the_commit_not_the_working_copy(self):
        self.assertEqual(self.read()[0], "none")
        self.assertEqual(self.read(self.keep())[0], "passed")

    def test_the_review_mark_s_reader_passes_it_by(self):
        self.assertEqual(mk.marks(mk.Source(self.root, self.keep())), [])
        self.assertEqual(mk.status(self.root)["answer"], "none")

    def test_it_counts_after_record_commits_and_a_clean_merge_from_main(self):
        self.keep()
        self.commit("docs/plans/p.md", "# P\n")
        self.git("checkout", "-q", "main")
        self.commit("docs/playbooks/b.md", "# B\n")
        self.git("checkout", "-q", "work")
        self.git("merge", "-q", "--no-edit", "main")
        self.assertEqual(self.read()[0], "passed")

    def test_a_later_change_ends_it(self):
        self.keep()
        self.commit("calc.py", "def add(a, b):\n    return b + a\n")
        self.assertEqual(self.read()[0], "none")
        self.assertIn("calc.py", self.read()[1])

    def test_a_mark_of_a_commit_main_already_holds_is_another_change_s(self):
        self.keep()
        self.git("branch", "-f", "main", "HEAD")
        self.commit("more.py", "X = 1\n")
        self.assertIn("no teach-back mark", self.read()[1])

    def test_a_change_main_took_part_of_is_not_the_one_explained(self):
        self.commit("more.py", "X = 1\n")
        self.teach("It adds, and more.", replies=[COVERED])
        self.git("branch", "-f", "main", self.tip)
        self.none("not the one that was explained")

    def test_a_mark_edited_by_hand_reads_none(self):
        self.edit(self.path, fingerprint="0" * 64)
        self.none("fingerprint")

    def test_a_mark_copied_to_another_commit_s_place_reads_none(self):
        self.path.rename(self.path.with_name("0" * 12 + "-teach-back.json"))
        self.none("is not where")

    def test_a_mark_with_no_session_behind_it_reads_none(self):
        self.edit(self.path, sessions=[])
        self.none("no graded session")

    def test_a_dispatch_record_changed_after_the_mark_reads_none(self):
        self.edit(self.root / self.mark()["sessions"][1]["record"], reply=STILL)
        self.none("is missing or is not the one")

    def test_the_verdict_is_read_from_the_graders_replies(self):
        self.rewrite(1, reply=STILL)
        self.none("leaves a gap")

    def test_a_first_session_alone_with_a_gap_reads_none(self):
        self.edit(self.path, sessions=self.mark()["sessions"][:1])
        self.none("leaves a gap")

    def test_a_session_ws_py_dispatch_started_by_hand_reads_none(self):
        self.rewrite(0, label="teach-back-grader")
        self.none("was not started by ws.py teach-back")

    def inputs(self, index, **changes):
        record = json.loads((self.root / self.mark()["sessions"][index]["record"]).read_text(encoding="utf-8"))
        self.rewrite(index, inputs=dict(record["inputs"], **changes))

    def test_a_session_of_another_plan_reads_none(self):
        self.inputs(0, plan="docs/plans/p.md")
        self.none("graded another change")

    def test_a_session_from_another_base_reads_none(self):
        self.inputs(0, **{"base commit": self.tip})
        self.none("graded another change")

    def test_a_session_of_another_commit_reads_none(self):
        self.rewrite(0, tip=self.base)
        self.none("graded another change")

    def test_a_session_that_did_not_close_reads_none(self):
        self.rewrite(1, outcome="timed-out")
        self.none("did not close")

    def test_a_follow_up_to_another_explanation_reads_none(self):
        self.inputs(1, explanation="It multiplies.")
        self.none("other questions or another explanation")

    def test_a_record_outside_the_dispatch_store_reads_none(self):
        mark = self.mark()
        text = (self.root / mark["sessions"][0]["record"]).read_text(encoding="utf-8")
        for place in ("docs/records/reviews/x.json", "docs/records/reviews/dispatches/work/x.json",
                      "docs/records/reviews/dispatches/../x.json"):
            with self.subTest(place):
                (self.root / place).write_text(text, encoding="utf-8")
                mark["sessions"][0]["record"] = place
                self.edit(self.path, sessions=mark["sessions"])
                why = t.status(self.root, self.head(), mk.Source(self.root))["why"]
                self.assertIn("is not where", why)

    def test_a_base_or_tip_that_is_no_commit_id_reaches_no_git_command(self):
        target = self.scratch / "written"
        self.edit(self.path, answer="skipped", reason="x", base=f"--output={target}")
        self.none("not a teach-back mark")
        why = t.verify(self.root, mk.Source(self.root), "x", dict(self.mark(), base=self.base, tip=f"--output={target}"))
        self.assertIn("not a teach-back mark", why)
        self.assertFalse(target.exists())

    def test_a_skip_with_no_reason_reads_none(self):
        self.edit(self.path, answer="skipped", reason="")
        self.none("no reason")

    def test_a_pass_outranks_a_skip(self):
        self.keep()
        passed = self.mark()
        skip = dict(passed, answer="skipped", reason="x", tip=self.head(), sessions=[])
        (self.root / t.mark_path("work", self.head())).write_text(json.dumps(skip), encoding="utf-8")
        head = self.keep()
        self.assertEqual(self.read(head)[0], "passed")
        self.path.unlink()
        self.assertEqual(t.status(self.root, head, mk.Source(self.root))["answer"], "skipped")

    def test_a_head_this_clone_does_not_hold_is_an_error_and_no_main_reads_none(self):
        with self.assertRaises(d.DispatchError):
            self.read("f" * 40)
        head = self.keep()
        self.git("branch", "-D", "main")
        answer, why = self.read(head)
        self.assertEqual(answer, "none")
        self.assertIn("merge base", why)

    def test_a_follow_up_to_other_questions_reads_none(self):
        self.inputs(1, questions="Q2: Is it good?")
        self.none("other questions")


class JudgeTests(unittest.TestCase):
    """A grader's reply holds together only when each row is graded and each gap, and nothing else, has a question."""

    def why(self, reply, name=t.TEMPLATES[0], **values):
        return t.judge(name, {"size": "full", **values}, reply)[1]

    def test_what_holds(self):
        self.assertIsNone(self.why(COVERED))
        self.assertIsNone(self.why(GAP))
        self.assertIsNone(self.why(GAP.replace("Q2:", "**Q2:**")))
        self.assertIsNone(self.why(ANSWERED, t.TEMPLATES[1], questions="Q2: What?"))

    def test_what_does_not(self):
        for reply, words in ((HEAD + "\nTeach-back graded", "no graded row"),
                             (COVERED.replace("| covered |", "| mostly |"), "row 1"),
                             (COVERED.replace("| 2 |", "| 1 |"), "row 1"),
                             (GAP.replace("Q2: What", "What"), "one question for each gap"),
                             (GAP.replace("Teach", "Q2: And again?\nTeach"), "one question for each gap"),
                             (COVERED.replace("No questions", "Q1: Why?"), "one question for each gap")):
            with self.subTest(words):
                self.assertIn(words, self.why(reply) or "it holds")
        self.assertNotIn("\x1b", self.why(COVERED.replace("| 1 |", "| 1\x1b[2J |")))
        self.assertIn("one row", self.why(COVERED, size="small"))
        self.assertIn("each question", self.why(ANSWERED, t.TEMPLATES[1], questions="Q2: What?\nQ3: Why?"))


if __name__ == "__main__":
    unittest.main()
