import unittest

import numpy as np

from pandora.chorus_irregular import H, history, irregular, measure


class TestIrregular(unittest.TestCase):
    def test_prior_only_and_local(self):
        x = np.array([[-1., 0.], [0., 2.], [0., 0.]])
        past, _ = history(x)
        np.testing.assert_array_equal(past, [[0, 0], [1/64, 0], [63/4096, 2/64]])
        np.testing.assert_array_equal(history(x[1:], history(x[:1])[1])[0], past[1:])

    def test_gaps(self):
        times = np.flatnonzero(irregular(121, H))
        for t, gap in zip(times, np.diff(times)):
            low, high = (23, 35) if (t // 1024) % 2 else (7, 12)
            self.assertTrue(low <= gap <= high)

    def test_silence_counts_only_for_correlation(self):
        x = np.array([[1.], [-1.], [1.], [-1.]])
        y = np.zeros((4, 23))
        y[:2, -2:] = x[:2]
        row = measure(x, np.ones((2, 23)), y)
        self.assertAlmostEqual(row["pulse16"], .5)
        self.assertEqual(row["events"], [2, 2])
        self.assertEqual(row["correct"], [1, 1])
