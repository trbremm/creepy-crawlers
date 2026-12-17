"""Check the transfer from the original probe to the motor experiment."""
import unittest

import numpy as np

from mendel import chorus
from volumes import chorus_arrow
from volumes.chorus_choice import compile_cloud, sense
from .chorus_choice import ARMS, GOAL, grow


class Choice(unittest.TestCase):
    def test_probe_equivalence_and_budget(self):
        board = chorus.grow(chorus.write(points=80, seed=71, arms=["fixed"]))
        nets = {arm: compile_cloud(board, arm) for arm in ARMS}
        narrow = nets["arrow"]
        np.testing.assert_array_equal(narrow["w"], nets["arrow_wide"]["w"])
        self.assertEqual(np.count_nonzero(narrow["inp"]), 20)
        self.assertEqual(np.count_nonzero(nets["arrow_wide"]["inp"]), 80)
        self.assertEqual(np.count_nonzero(narrow["w"]), np.count_nonzero(nets["flat_thin"]["w"]))
        for arm in ("flat", "arrow", "arrow_wide"):
            probe = chorus_arrow.run(board, arm, 1 if arm == "flat" else 4, 1, 50, 1.5)
            noise = np.random.default_rng([71, 1, 103])
            x = np.zeros(80)
            for bit, expected in zip(probe["bits"], probe["states"]):
                x = sense(nets[arm], x, bit, 0., noise.standard_normal(80))
                np.testing.assert_array_equal(x.astype(np.float32), expected)

    def test_fixed_request(self):
        with self.assertRaises(ValueError):
            grow(GOAL + " Always go right.", None)
