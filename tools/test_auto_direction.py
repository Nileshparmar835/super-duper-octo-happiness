import json
import unittest
from pathlib import Path

from qwen_ryan import plan_voice
from ryan_delivery import delivery, infer
from series_style import RYAN, require_ryan


class AutoDirection(unittest.TestCase):
    def test_example(self):
        path = Path(__file__).resolve().parents[1] / "qwen3-tts/examples/automatic.json"
        rows = json.loads(path.read_text())
        lines = [[i * 4, row["text"]] for i, row in enumerate(rows)]
        story = {"shots": [], "duration": 24}
        self.assertEqual(
            [delivery(story, lines, i, {})["tone"] for i in range(6)],
            ["hook", "test", "suspense", "reveal", "explain", "payoff"],
        )

    def test_shifts(self):
        for line, expected in [
            ("The brakes failed.", "urgent"),
            ("They made it out just in time.", "relief"),
            ("It's a million times bigger.", "wonder"),
            ("Two people died.", "serious"),
            ("The lever pulls the spring.", "story"),
        ]:
            self.assertEqual(infer(line, 1, 4), expected)
        self.assertEqual(infer("The tiny wheel.", 1, 4, "What keeps you in?"), "reveal")

    def test_guard(self):
        require_ryan(RYAN, None, False)
        for args in [
            ("M5", None, False),
            (RYAN, "other.wav", False),
            (RYAN, None, True),
        ]:
            with self.assertRaises(ValueError):
                require_ryan(*args)

    def test_pacing(self):
        folder = Path(__file__).resolve().parents[1] / "docs/examples/ryan"
        cue = next(plan_voice(folder, [[0, "One two three four five."]], 1))
        self.assertTrue(cue["review_pacing"])
        self.assertNotIn(cue["direction"], cue["text"])
