"""Regression checks for the curved time-axis experiment."""
import unittest
import numpy as np
from .curved_time import dna, tissue, world


class CurvedTime(unittest.TestCase):
    def test_metric_limit_and_budget(self):
        card = dna.write(71)
        with self.assertRaises(ValueError):
            dna.grow(dict(card, max_k=0))
        b = dna.grow(card)
        np.testing.assert_allclose(tissue.metric(b, 1e-8), tissue.metric(b, 0), atol=1e-7)
        flat, bent = [tissue.circuit(b, k)[1] for k in (0., 1.)]
        self.assertFalse(np.allclose(flat, bent))
        np.testing.assert_array_equal(flat != 0, bent != 0)
        np.testing.assert_allclose(abs(flat).sum(1), abs(bent).sum(1))

    def test_causal_arrival(self):
        b = dna.grow(dna.write(76))
        tissue.develop(b, True)
        c = tissue.circuit(b, tissue.pressure(b))
        x, noise, _ = world(74403, 1, len(c[0]))
        states = list(tissue.propagate(b, c, x, noise[:4]))
        for t, s in enumerate(states):
            self.assertFalse(np.ptp(s[:, c[2] > t], axis=0).any())
        self.assertTrue(np.ptp(states[-1][:, c[2] == 3], axis=0).any())
        cut = (c[0], np.zeros_like(c[1]), *c[2:])
        last = list(tissue.propagate(b, cut, x, noise[:4]))[-1]
        self.assertFalse(np.ptp(last, axis=0).any())
