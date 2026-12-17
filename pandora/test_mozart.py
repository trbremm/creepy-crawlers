import unittest

import numpy as np

from mozart import inspect
from pandora.mozart import run, assay, torch


class MozartTests(unittest.TestCase):
    def test_population_ratios(self):
        # Repeated sparse tissue events, three related intervals and a silent port.
        t = np.arange(768)
        x = {str(n): (t % n == 0).astype(float) for n in (24, 16, 12)}
        result = inspect(dict(x, quiet=np.zeros(len(t))))
        self.assertIsNone(result["lines"]["quiet"]["period"])
        self.assertEqual(len(result["triples"]), 1)
        self.assertGreater(result["triples"][0]["weakest"], .99)
        self.assertEqual(result["relations"][0]["rate_b_over_a"], "3/2")
        self.assertAlmostEqual(result["lines"]["24"]["period"], 24)

    def test_invalid_traces(self):
        with self.assertRaises(ValueError):
            inspect({"x": [0]*60, "y": [1]*61})
        with self.assertRaises(ValueError):
            inspect({"x": [np.nan]*64})

    def test_cut_and_direction(self):
        before = torch.get_num_threads()
        self.addCleanup(torch.set_num_threads, before)
        torch.set_num_threads(1)
        closed = run(131, 7, 0)
        live = run(131, 7)
        np.testing.assert_array_equal(closed[:4], live[:4])
        np.testing.assert_array_equal(closed[12:16], closed[16:])
        np.testing.assert_array_equal(closed[16:], live[16:])
        self.assertFalse(np.array_equal(live[12:16], live[16:]))
        self.assertEqual(assay(closed)["scores"]["open"], assay(live)["scores"]["closed"])
