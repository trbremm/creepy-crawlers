"""Independent checks on archived task behavior, including the failed proposal."""
import unittest


import torch

from .dialect import ROOT, freeze
from .dialect_audit import proof, larger, swap


class Dialects(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.teams = [freeze(ROOT / f"stage{k}.pt") for k in (11, 29, 47)]

    def test_graph(self):
        failed, *exact = self.teams
        self.assertTrue(proof(failed))
        self.assertEqual(failed["w"][0], failed["w"][4])
        for team in exact:
            self.assertFalse(proof(team))
            for i, s in enumerate(team["w"]):
                a, b, c = map(int, f"{i:03b}")
                self.assertEqual(team["r"][s], [a ^ b, a ^ c, b ^ c])
                self.assertEqual(team["u"][s], [team["w"][i ^ k] for k in (4, 2, 1)])

    def test_migration(self):
        _, a, b = self.teams
        for source, dest in ((a, b), (b, a)):
            result = swap(source, dest)
            self.assertEqual((result["raw"], result["translated"]), (54, 108))
            self.assertEqual(larger(source, dest), dict(local=192, cross=128))


if __name__ == "__main__":
    torch.set_num_threads(1)
    unittest.main()
