"""Gland cuts on the same saved brain and the same sensory history."""
import unittest
from .aster_glands import batch, mendel


class Glands(unittest.TestCase):
    def test_closed(self):
        card = mendel.write()
        card["caps"]["heading"] = 0
        with self.assertRaises(ValueError):
            mendel.grow(card)

    def test_cuts(self):
        board = mendel.grow(mendel.write())
        cuts = [{}, {"off": True}, {"freeze": True}, {"motor": True}, {"invert": True}]
        runs = batch(board, [dict(seed=301, steps=40, samples=[], cut=cut, check=True)
                             for cut in cuts])
        full, off, frozen, still, inverted = runs
        self.assertEqual(full["first"], off["first"])
        self.assertNotEqual(full["decisions"], off["decisions"])
        self.assertEqual(still["powered"], 0)
        self.assertEqual(frozen["restart"]["saved"]["aster"]["writes"], 0)
        for cap in frozen["restart"]["saved"]["glands"]:
            self.assertEqual(sum(cap["fluid"]), 0)
        self.assertEqual(inverted["history"][0][2]["gate"], 0)
        self.assertEqual(full["history"][0][2]["gate"], 1)
        checkpoint = full["restart"]
        # From one checkpoint, block one receptor for one sample.
        one = dict(saved=checkpoint["saved"], samples=checkpoint["samples"][:1])
        hashes = batch(board,[dict(**one,cut=cut) for cut in
                              ({},{"rigid":True},{"noWriteGain":True},{"noReadGain":True})])
        self.assertEqual(len(set(hashes)),4)
