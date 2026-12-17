"""Regression test for the live consumer, the power-on state and the decision source."""
import os
import unittest
from unittest.mock import patch
from .live import ch, np


class LatchTest(unittest.TestCase):
    def test_isolated_default_and_restart(self):
        with patch.dict(os.environ, {"DRIVES": "scaffold"}), \
                patch.object(ch, "Latch", side_effect=AssertionError), \
                patch.object(ch.BitLatch, "comparators", side_effect=AssertionError):
            os.environ.pop("LATCH", None)
            for board in ["hand", "dial"]:
                brain = ch.Brain(board, 2, 1)
                for _ in range(2):
                    brain.reset(2)
                    self.assertIsInstance(brain.latch, ch.FeedbackLatch)
                    obs = ch.WD.Meadow([29450,29451]).obs()
                    for value, held in [(.45,0),(.751,1),(.45,1),(.15,1),(.149,0),(.75,0)]:
                        brain.step({**obs, "fatigue": np.full(2, value)})
                        np.testing.assert_array_equal(brain.last["held"], [held,held])
                    with patch.object(brain.latch.cell, "step", return_value=np.zeros(4)):
                        brain.step({**obs, "fatigue": np.ones(2)})
                        np.testing.assert_array_equal(brain.last["held"], [0,0])

    def test_missing_supplier(self):
        with self.assertRaises(ValueError):
            ch.make_latch("typo",1,1,None)

    def test_finite_precision_limit(self):
        c = ch.make_latch(ch.DEFAULT_LATCH, 1, 1, np.random.default_rng(461))
        above = np.array([np.nextafter(.75, 1.)])
        self.assertEqual(ch.Latch(1).step(above)[0], 1)
        self.assertEqual(c.step(above)[0], 0)


if __name__ == "__main__":
    unittest.main()
