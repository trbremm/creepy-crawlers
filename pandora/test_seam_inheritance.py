import unittest

from mendel import seam_inheritance as genome, seams
from pandora.births import inputs
from pandora.seam_births import worker


class Inheritance(unittest.TestCase):
    def setUp(self):
        self.signs = [1]*len(seams.grow(seams.write())["bonds"])
        self.signs[7] = -1

    def test_only_polarity(self):
        gene = genome.write(self.signs)
        for bad in (dict(gene, activity=[]), dict(gene, format="other"),
                    dict(gene, founder=dict(gene["founder"], heading=0)),
                    dict(gene, signs=self.signs[1:]), dict(gene, signs=self.signs+[1]),
                    *(dict(gene, signs=[v]+self.signs[1:]) for v in (0, True, 1., "1"))):
            with self.assertRaises(ValueError):
                genome.grow(bad)

    def test_birth_and_checkpoint_precedence(self):
        gene = genome.write(self.signs)
        board = genome.grow(gene)
        gene["signs"][7] = 1
        with worker("seam_inheritance") as run:
            start = run(board, None, [])["state"]
            self.assertEqual(start["seams"]["sign"], self.signs)
            for key in ("activity", "familiar", "bend"):
                self.assertFalse(any(start[key]))
            self.assertFalse(any(start["seams"]["load"]))
            self.assertEqual(start["seams"]["count"], 0)
            trained = run(board, None, inputs(0, 20)+inputs(20, 40, [.05, 0]))["state"]
            self.assertNotEqual(trained["seams"]["sign"], self.signs)
            self.assertEqual(run(board, trained, [])["state"], trained)
