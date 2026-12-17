"""Local interventions and replay checks for the outer seam lead."""
import json
import unittest

import numpy as np

from pandora.chorus_outer import OUT, score
from mendel import chorus
from volumes import chorus_outer as seam, chorus_slow as slow


class OuterTest(unittest.TestCase):
    def test_change_neighbour_and_reverse_in_place(self):
        x = np.ones((2, 4096))
        x[1] = 0
        x[1, ::16] = 4
        a = seam.calibrate(x)
        np.testing.assert_array_equal(a[:, 0], seam.calibrate(-x[:1])[:, 0])
        np.testing.assert_array_equal(a[:, ::-1], seam.calibrate(x[::-1]))
        switched = seam.calibrate(np.hstack((x, x[::-1])))[4096:]
        np.testing.assert_allclose(switched[-1], a[-1, ::-1], atol=2e-7)
        # First 181 ticks still favour the old port, then the order stays reversed.
        np.testing.assert_array_equal(switched[:, 0] < switched[:, 1], np.arange(4096) >= 181)

    def test_prior_flat_reader(self):
        ref = json.loads(OUT.with_name("pulse-fresh.json").read_bytes())[0]
        self.assertEqual(ref["arm"], "flat")
        card = chorus.write(points=600, seed=ref["seed"], arms=["fixed"])
        card.update(noise=.02, bias=.3)
        board = chorus.grow(card)
        result = score(*(slow.run(board, "fast", i, 9000, 1.5) for i in (1, 2)))
        for key in ("fast", "lag16", "lag32"):
            self.assertAlmostEqual(result[key], ref["300"][key], places=7)
        self.assertEqual(result["correct16"], ref["300"]["correct"])
