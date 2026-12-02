import contextlib
import io
import os
import tempfile
import unittest
from unittest import mock

from agent.__main__ import main
from agent.analyzer import analyze, best
from agent.data import DataError, load_videos
from agent.ideas import make_ideas

SAMPLE = os.path.join(os.path.dirname(__file__), "..", "data", "sample_videos.csv")
HEADER = "title,topic,hook_style,length_seconds,views,likes,comments,shares,saves\n"


def load_text(text):
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "videos.csv")
        with open(path, "w", encoding="utf-8") as file:
            file.write(text)
        return load_videos(path)


class AgentTests(unittest.TestCase):
    def test_engagement_rate(self):
        video = load_text(HEADER + "A,x,list,10,100,5,2,2,1\n")[0]
        self.assertAlmostEqual(video.engagement_rate, 0.10)

    def test_zero_views_does_not_crash(self):
        video = load_text(HEADER + "A,x,list,10,0,0,0,0,0\n")[0]
        self.assertEqual(video.engagement_rate, 0.0)

    def test_bad_inputs_give_clear_errors(self):
        for text in ["title\nA\n", HEADER, HEADER + "A,x,list,10,-5,0,0,0,0\n",
                     HEADER + "A,x,list,10,1.5k,0,0,0,0\n", HEADER + "A,,list,10,1,0,0,0,0\n"]:
            with self.subTest(text=text), self.assertRaises(DataError):
                load_text(text)

    def test_finds_best_hook_in_sample(self):
        self.assertEqual(best(analyze(load_videos(SAMPLE))["hooks"]).name, "mistake")

    def test_no_winner_from_one_video(self):
        videos = load_text(HEADER + "A,x,list,10,100,1,1,1,1\n")
        self.assertIsNone(best(analyze(videos)["hooks"]))

    def test_preferred_hook_comes_first(self):
        ideas = make_ideas("home cooking", "story")
        self.assertEqual(ideas[0]["style"], "story")
        self.assertEqual(len(ideas), 3)
        self.assertIn("#homecooking", ideas[0]["hashtags"])

    def test_commands(self):
        for args, code in [(["analyze", SAMPLE], 0), (["ideas", "cooking", "--data", SAMPLE], 0),
                           (["analyze", "nope.csv"], 1), (["ideas", "  "], 1)]:
            with self.subTest(args=args), contextlib.redirect_stdout(io.StringIO()), \
                    contextlib.redirect_stderr(io.StringIO()), \
                    mock.patch.dict(os.environ, {}, clear=True):
                self.assertEqual(main(args), code)


if __name__ == "__main__":
    unittest.main()
