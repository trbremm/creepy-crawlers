import unittest

import numpy as np

from pandora.chorus_local import cycles, geometry, pairs, rank


class LocalTests(unittest.TestCase):
    def test_only_source_has_pulse_input(self):
        for reverse in (True, False):
            (b, ports, _), masks = geometry(127, reverse)
            a = masks["source"]
            self.assertTrue(masks["contact"].any() and masks["deeper"].any())
            self.assertFalse(ports[1, ~a].any())
            self.assertFalse(b["w"][a[:, None] & ~a[b["idx"]]].any())
            np.testing.assert_array_equal(sum(m.astype(int) for m in masks.values()), 1)

    def test_phase_and_null(self):
        x = np.zeros((32, 1))
        x[3] = 4
        x[27] = -4
        c = cycles(x)
        np.testing.assert_allclose(c[0], -c[1])
        self.assertEqual(rank(c[None], c[0]), [1., 0.])
        self.assertEqual(rank(c[None]*0, c[0]), [.5, .5])

    def test_shared_future_cannot_change_past(self):
        recipe, masks = geometry(127, False)
        x = next(pairs(recipe, 16, 1))
        y = next(pairs(recipe, 16, 1, True))
        np.testing.assert_array_equal(y[0], 0.)
        np.testing.assert_array_equal(x[5], x[9])
        self.assertTrue(np.any(x[0, masks["contact"]]))
