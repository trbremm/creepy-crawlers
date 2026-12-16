"""Offline checks for the local hive handoff. No inference."""
import unittest
from crossed import PAIRS, FRESH, decode, render, swap
from ferry import draw


class HandoffTest(unittest.TestCase):
    def test_strict_ports(self):
        self.assertEqual(decode("1 3", 2), (1, 3))
        self.assertEqual(decode("4", 1), (4,))
        for raw in ("", "2 2", "2\n2", "1234567890", "two"):
            self.assertIsNone(decode(raw, 1))
        self.assertIsNone(decode("1  3", 2))
        self.assertIsNone(render(swap(None), 4))

    def test_orientation(self):
        for pair in PAIRS + FRESH:
            self.assertEqual(swap(swap(pair)), pair)
            for width in range(4, 10):
                self.assertNotEqual(render(pair, width), render(swap(pair), width))
                if pair == (1, 3):
                    self.assertEqual(render(pair, width), draw((True,) * width).splitlines()[1])
