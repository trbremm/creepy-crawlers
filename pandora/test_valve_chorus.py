import unittest
import numpy as np
from .valve_chorus import score, replay


class ReaderTests(unittest.TestCase):
    def test_same_sign_collision(self):
        y = np.zeros((40, 2), int)
        y[32, 1] = 2
        p = y.copy()
        p[32, 1] = 1
        c = score(y, p, [([(0, 0, 1), (1, 0, 2)], 0)])
        self.assertEqual((c['hit'], c['missed'], c['collision_both']), (1, 1, 0))

    def test_causal(self):
        class Echo:
            def tick(self, active):
                return active
        _, x, y = replay(Echo(), (1,), ([{}]*10+[{0:1}]+[{}]*40, [([(0, 0, 1)], 0)]))
        self.assertEqual(np.flatnonzero(x.sum(1)).tolist(), list(range(10, 43)))
        self.assertEqual(np.flatnonzero(y.sum(1)).tolist(), [32])
