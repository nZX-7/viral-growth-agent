"""AI mode tests. Replies are faked: no internet, no key, no cost."""

import contextlib
import io
import json
import os
import unittest
import urllib.error
from unittest import mock

from agent import ai
from agent.__main__ import main
from agent.analyzer import analyze
from agent.data import load_videos
from agent.evidence import build_evidence

SAMPLE = os.path.join(os.path.dirname(__file__), "..", "data", "sample_videos.csv")
KEY = "test-key-not-real"


def idea(**changes):
    value = {
        "title": "Crispy rice rescue",
        "hook_style": "mistake",
        "hook": "Lifting the lid is ruining your rice.",
        "script": ["Show mushy rice.", "Show the fix."],
        "editing_directions": ["Open on a close-up."],
        "caption": "Keep the lid on.",
        "hashtags": ["#rice", "cooking tips"],
        "hypothesis": "A visible mistake may keep people watching.",
        "how_to_test": "Post it and compare with your usual video.",
        "evidence_ids": ["hooks:mistake"],
    }
    value.update(changes)
    return value


def reply(ideas=None, stop="end_turn", text=None):
    if text is None:
        text = json.dumps({"ideas": [idea(), idea(), idea()] if ideas is None else ideas})
    content = [{"type": "thinking", "thinking": ""}, {"type": "text", "text": text}]
    return json.dumps({"stop_reason": stop, "content": content}).encode()


def run(args, key=KEY, **send):
    """Run a command with a fake sender. Returns code, screen text, errors, sender."""
    out, err = io.StringIO(), io.StringIO()
    env = {ai.KEY_VARIABLE: key} if key else {}
    with mock.patch.dict(os.environ, env, clear=True), \
            mock.patch.object(ai, "send", **(send or {"return_value": reply()})) as sender, \
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(args)
    return code, out.getvalue(), err.getvalue(), sender


def http_error(code, body):
    return urllib.error.HTTPError(ai.API_URL, code, "x", {}, io.BytesIO(body))


class ModeTests(unittest.TestCase):
    def test_ai_mode_shows_measured_facts_and_labels(self):
        code, out, err, sender = run(["ideas", "rice", "--data", SAMPLE])
        self.assertEqual(code, 0)
        for text in ["AI video ideas", "median views 29,500", "Hypothesis (untested)",
                     "Editing:", "#cookingtips", "No idea is guaranteed"]:
            self.assertIn(text, out)
        self.assertNotIn("WARNING", out)
        self.assertNotIn(KEY, out + err)
        body, key = sender.call_args.args
        self.assertEqual(key, KEY)
        self.assertNotIn(KEY, json.dumps(body))
        self.assertIn("hooks:mistake", body["messages"][0]["content"])

    def test_no_key_uses_offline_mode_without_internet(self):
        code, out, _, sender = run(["ideas", "rice"], key=None)
        self.assertEqual(code, 0)
        self.assertIn("OFFLINE MODE", out)
        sender.assert_not_called()

    def test_offline_flag_wins_over_key(self):
        code, out, _, sender = run(["ideas", "rice", "--offline"])
        self.assertEqual(code, 0)
        self.assertIn("OFFLINE MODE (as requested)", out)
        sender.assert_not_called()

    def test_ai_flag_without_key_is_an_error(self):
        code, out, err, sender = run(["ideas", "rice", "--ai"], key=None)
        self.assertEqual((code, out), (1, ""))
        self.assertIn(ai.KEY_VARIABLE, err)
        sender.assert_not_called()

    def test_analyze_never_uses_ai(self):
        code, _, _, sender = run(["analyze", SAMPLE])
        self.assertEqual(code, 0)
        sender.assert_not_called()

    def test_bad_csv_stops_before_sending(self):
        code, _, _, sender = run(["ideas", "rice", "--data", "nope.csv"])
        self.assertEqual(code, 1)
        sender.assert_not_called()

    def test_model_can_be_changed(self):
        with mock.patch.dict(os.environ, {ai.KEY_VARIABLE: KEY, ai.MODEL_VARIABLE: "other"},
                             clear=True), \
                mock.patch.object(ai, "send", return_value=reply([idea(evidence_ids=[])] * 3)) as s:
            ai.generate_ideas("rice", {})
        self.assertEqual(s.call_args.args[0]["model"], "other")


class FailureTests(unittest.TestCase):
    def assert_fails(self, expected, **send):
        code, out, err, _ = run(["ideas", "rice", "--data", SAMPLE], **send)
        self.assertEqual((code, out), (1, ""))
        self.assertIn(expected, err)
        self.assertIn("--offline", err)
        self.assertNotIn(KEY, err)

    def test_api_errors(self):
        body = json.dumps({"error": {"message": f"bad {KEY}"}}).encode()
        for status, expected in [(401, "not accepted"), (404, "VGA_MODEL"),
                                 (429, "usage limit"), (500, "had a problem"), (529, "busy")]:
            with self.subTest(status=status):
                self.assert_fails(expected, side_effect=http_error(status, body))

    def test_unreadable_error_body(self):
        self.assert_fails("error 502", side_effect=http_error(502, b"<html>"))

    def test_network_problems(self):
        for problem in [urllib.error.URLError("down"), TimeoutError(), ConnectionResetError()]:
            with self.subTest(problem=problem):
                self.assert_fails("could not reach", side_effect=problem)

    def test_invalid_replies(self):
        missing = idea()
        del missing["hook"]
        bad = [
            b"not json", b"[]", b"{}", b"\xff", reply(text="hello"), reply(text="[]"),
            reply([]), reply([idea()]), reply([missing] * 3), reply(["x"] * 3),
            reply([idea(hook="  ")] * 3), reply([idea(script="one")] * 3),
            reply([idea(script=[1, 2])] * 3), reply([idea(hashtags=["#"])] * 3),
            reply([idea(hook_style="dance")] * 3),
            reply([idea(evidence_ids=["hooks:invented"])] * 3),
            reply([idea(evidence_ids=[{}])] * 3), reply(stop="tool_use"),
        ]
        for raw in bad:
            with self.subTest(raw=raw[:80]):
                self.assert_fails("could not use", return_value=raw)

    def test_refusal_and_cut_off(self):
        self.assert_fails("declined", return_value=reply(stop="refusal", text="no"))
        self.assert_fails("cut off", return_value=reply(stop="max_tokens", text="{"))

    def test_malformed_key_is_not_printed(self):
        code, _, err, sender = run(["ideas", "rice"], key="secret\nvalue")
        self.assertEqual(code, 1)
        self.assertNotIn("secret", err)
        sender.assert_not_called()


class SafetyTests(unittest.TestCase):
    def test_risky_claims_get_a_warning(self):
        risky = [idea(hypothesis="This is guaranteed to get 50,000 views.")] * 3
        _, out, _, _ = run(["ideas", "rice", "--data", SAMPLE], return_value=reply(risky))
        self.assertIn("WARNING", out)

    def test_control_characters_are_removed(self):
        raw = reply([idea(hook="Hi\x1b[2J there")] * 3)
        _, out, _, _ = run(["ideas", "rice", "--data", SAMPLE], return_value=raw)
        self.assertNotIn("\x1b", out)

    def test_evidence_is_limited_and_marks_weak_groups(self):
        facts = build_evidence(analyze(load_videos(SAMPLE)))
        self.assertIn("too few to trust", facts["hooks:story"])
        self.assertNotIn("too few to trust", facts["hooks:mistake"])

    def test_request_uses_current_headers_and_refuses_redirects(self):
        with mock.patch("urllib.request.OpenerDirector.open") as opened:
            opened.return_value.__enter__.return_value.read.return_value = b"ok"
            self.assertEqual(ai.send({"model": "m"}, KEY), b"ok")
        request = opened.call_args.args[0]
        self.assertEqual(request.full_url, ai.API_URL)
        self.assertEqual(request.get_header("X-api-key"), KEY)
        self.assertEqual(request.get_header("Anthropic-version"), ai.API_VERSION)
        self.assertIsNone(ai._NoRedirect().redirect_request())


if __name__ == "__main__":
    unittest.main()
