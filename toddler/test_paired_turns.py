"""Regression checks for the archived comparison."""
import unittest
from unittest.mock import patch

from .paired_turns import compare
from .replay import archive, replay


class PairedTurns(unittest.TestCase):
    def test_digest_before_decode(self):
        with patch("pathlib.Path.read_bytes", return_value=b"changed"):
            with self.assertRaisesRegex(ValueError, "Changed archive"):
                archive("results", 11)

    def test_disputed_turns(self):
        self.assertEqual(replay(), dict(cue_pairs=144, reversed_probes=144, tied_picks=144))
        result = compare()
        self.assertEqual((result["pairs"], result["selected"]), (144, 288))
        arms = result["arms"]
        for arm in ("cut", "quiet", "awake", "frozen"):
            self.assertEqual(arms[arm]["both_tied"], 144)
        for arm, first in (("dream", 72), ("open", 48)):
            self.assertEqual(arms[arm], dict(both_tied=0, same_choice=144,
                             first_correct=first, second_correct=144-first, both_correct=0))
