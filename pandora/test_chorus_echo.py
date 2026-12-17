import unittest

import numpy as np

from pandora.chorus_echo import LAST, WIDTH, contrast, trains
from volumes.chorus_slow import signals


class TestEcho(unittest.TestCase):
    def test_paired_bursts(self):
        a, b = [v.reshape(-1, WIDTH) for v in trains(121, 12)]
        np.testing.assert_array_equal(a[:, [0, LAST]], b[:, [0, LAST]])
        for x, y in zip(a, b):
            np.testing.assert_array_equal(x[x != 0], y[y != 0])
            self.assertFalse(x[LAST+1:].any() or y[LAST+1:].any())

    def test_omissions_exclude_delayed_real_pulse(self):
        a, _ = trains(121, 12)
        np.testing.assert_array_equal(contrast(np.roll(a, 16)), [4, 0, 0])
        np.testing.assert_array_equal(contrast(np.ones_like(a)), [0, 0, 0])

    def test_training_draw_pairing(self):
        board = {"card": {"seed": 121}}
        for period, draw in [(8, 4), (32, 5)]:
            x, y = [signals(board, draw, 8192, (1, p)) for p in (16, period)]
            np.testing.assert_array_equal(x[0], y[0])
            n = 8192 // max(16, period)
            np.testing.assert_array_equal(np.sign(x[1, ::16][:n]), np.sign(y[1, ::period][:n]))
