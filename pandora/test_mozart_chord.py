from collections import Counter
from itertools import combinations
import unittest

import numpy as np

from pandora.mozart_chord import evaluate, features, sweep


class ChordTests(unittest.TestCase):
    def test_exact_balance_in_every_proper_subset(self):
        delays, y = sweep()
        for size in (1, 2):
            for cols in combinations(range(3), size):
                a, b = [Counter(map(tuple, delays[y == sign][:, cols])) for sign in (1, -1)]
                self.assertEqual(a, b)
        self.assertEqual(len(set(map(tuple, delays))), 512)

    def test_common_phase_cancels(self):
        rng = np.random.default_rng(42)
        x = np.exp(1j*rng.normal(size=(11, 3, 9)))
        shifted = x*np.exp(1j*rng.normal(size=(11, 1, 9)))
        np.testing.assert_allclose(features(x)["ABC"], features(shifted)["ABC"])

    def test_perfect_delay_and_no_response(self):
        phase = np.exp(-2j*np.pi*np.arange(17)/16)
        local = np.broadcast_to(phase[None, :, None], (4, 17, 9))
        r = evaluate([local]*3, False, 151)
        for k in ("ABC", "ABC_all", "frozen"):
            self.assertEqual(r[k], [1.]*9)
        for k in ("A", "B", "C", "AB_all", "AC_all", "BC_all", "cut"):
            self.assertEqual(r[k], [.5]*9)
        blank = evaluate([np.ones_like(local)]*3, False, 151)
        self.assertEqual(blank["ABC"], [.5]*9)
        common = evaluate([local]*3, True, 151)
        self.assertEqual(common["A"], [1.]*9)
        self.assertEqual(common["ABC"], [.5]*9)
