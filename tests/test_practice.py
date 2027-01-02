"""No API key, desktop, internet connection or paid service required."""
import io
import os
import sys
import unittest
from contextlib import redirect_stdout, redirect_stderr
from unittest.mock import Mock, patch

from src import call_once, gemini_window


class PracticeTests(unittest.TestCase):
    def test_windows_input(self):
        for value in ("", "...uUrg", "x" * 21 + " ", "한" * 24, "a" * 24 + "\x16"):
            self.assertTrue(gemini_window.check(value))
        self.assertEqual(gemini_window.check("test-only-" * 4), "")

    def window(self, previous=None, cancel=False, fail=False):
        tk = Mock()
        sample = "practice-only-" * 3
        tk.Entry.return_value.get.return_value = sample

        def submit():
            if not cancel:
                tk.Button.call_args.kwargs["command"]()

        def simulate():
            self.assertEqual(os.environ["AI_API_KEY"], sample)
            if fail:
                raise TimeoutError()
            return 0

        tk.Tk.return_value.mainloop.side_effect = submit
        env = {} if previous is None else {"AI_API_KEY": previous}
        output = io.StringIO()
        with patch.dict(sys.modules, {"tkinter": tk}), patch.dict(os.environ, env, clear=True), \
                patch.object(gemini_window, "main", side_effect=simulate) as send, \
                redirect_stdout(output), redirect_stderr(output):
            if fail:
                with self.assertRaises(TimeoutError):
                    gemini_window.practice()
            else:
                self.assertEqual(gemini_window.practice(), 2 if cancel else 0)
            self.assertEqual(send.call_count, 0 if cancel else 1)
            self.assertEqual(os.environ.get("AI_API_KEY"), previous)
            self.assertNotIn(sample, output.getvalue())

    def test_cleanup(self):
        self.window()

    def test_restore_previous(self):
        self.window(previous="existing")

    def test_cleanup_on_exception(self):
        self.window(fail=True)

    def test_cancel_without_request(self):
        self.window(cancel=True)

    def test_same_question_and_destination(self):
        self.assertEqual((gemini_window.URL, gemini_window.PROMPT),
                         (call_once.URL, call_once.PROMPT))
        for app in (gemini_window, call_once):
            self.assertIsNone(app.NoRedirect().redirect_request(
                None, None, 302, "", {}, "https://example.invalid/"))
