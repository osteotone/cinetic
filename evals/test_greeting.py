"""Checks for the project skill, greeting animation and original stereo score."""

import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents/skills/cinetic-studio"
FONT = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
sys.path[:0] = [str(ROOT / "examples/hello-world"), str(ROOT / "skills/cinetic-studio/scripts")]
try:
    from art import Greeting
    from score import RATE, compose
finally:
    del sys.path[:2]


class GreetingTests(unittest.TestCase):
    def test_repo_skill_uses_bundled_source(self):
        self.assertEqual(SKILL.resolve(), ROOT / "skills/cinetic-studio")
        self.assertIn("name: cinetic-studio", (SKILL / "SKILL.md").read_text("utf8"))

    @unittest.skipUnless(FONT.is_file(), "Install fonts-dejavu-core for the reference typeface")
    def test_movement_and_final_hold(self):
        shot = Greeting(FONT, "Hello World", 320)
        self.assertEqual(shot.full.text, "Hello World")
        title = shot.scene(9, 540)
        self.assertEqual(title.shape, (180, 320, 3))
        self.assertTrue(np.array_equal(title, shot.scene(599 / 60, 599)))
        self.assertGreater(np.mean(shot.scene(3, 180) != shot.scene(4, 240)), 0.05)
        for words in ["Hello", "Go Go", "Good Morning"]:
            with self.subTest(words=words):
                alt = Greeting(FONT, words, 320)
                self.assertTrue(alt.full.fits((0, 0, 1920, 1080)))
                self.assertFalse(np.array_equal(title, alt.scene(9, 540)))

    def test_score_length_and_channels(self):
        music = compose()
        self.assertEqual(music.shape, (10 * RATE, 2))
        self.assertTrue(np.isfinite(music).all())
        self.assertGreater(np.std(music[:, 0] - music[:, 1]), 0.01)
