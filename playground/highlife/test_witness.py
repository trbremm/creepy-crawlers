"""Check which observations distinguish two teachers. Never runs in play."""
import unittest
from itertools import combinations

from .swaps import Y, exchange, infer


class SwapWitness(unittest.TestCase):
    def test_one_missing_label(self):
        ordinary = dict(enumerate(Y.tolist()))
        outer = set(range(9)) - {4}
        for site in outer:
            with self.subTest(site=site):
                patch = 1 << site
                changed = dict(ordinary)
                changed[patch] *= -1
                seen = {i: v for i, v in ordinary.items() if i != patch}
                self.assertEqual(seen, {i: v for i, v in changed.items() if i != patch})
                swaps, filled = infer(seen)
                self.assertEqual(set(swaps), set(combinations(sorted(outer), 2)))
                self.assertEqual(filled, ordinary)
                self.assertNotEqual(filled[patch], changed[patch])
                revealed, labels = infer(changed)
                self.assertEqual(labels, changed)
                self.assertEqual(set(revealed), {pair for pair in swaps if site not in pair})
                for a, b in set(swaps) - set(revealed):
                    other = exchange(patch, a, b)
                    self.assertNotEqual(changed[patch], changed[other])

    def test_no_witness_needed_for_fixed_input(self):
        # The empty patch is fixed by every exchange. Its label stays unknown.
        swaps, filled = infer(dict(enumerate(Y.tolist()[1:], start=1)))
        self.assertEqual(len(swaps), 28)
        self.assertNotIn(0, filled)
