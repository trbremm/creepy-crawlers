import unittest
from mendel.fusion import grow, write


class Fusion(unittest.TestCase):
    def test_scales(self):
        for face in ("ring", "square"):
            stages = grow(write(face))
            for n, g in zip((1, 2, 4), stages):
                self.assertEqual(len(g["boundary"]), 2*n)
                self.assertEqual(len(g["edges"]), n*430+25*(n-1))
                edges = {tuple(sorted((a,b))) for a,b,_,_ in g["edges"]}
                self.assertEqual(len(edges), len(g["edges"]))
                self.assertTrue(all(0 <= a < b < 175*n for a,b in edges))
                for tag in range(1,n):
                    self.assertEqual(sum(t == tag for *_,t in g["edges"]), 25)
            for a,b in zip(stages,stages[1:]):
                self.assertEqual(a["edges"],b["edges"][:len(a["edges"])])
                self.assertEqual(a["boundary"],b["boundary"][::2])

    def test_unvalidated_change(self):
        card = write("ring")
        card["leaf"]["damping"] = 1
        with self.assertRaises(ValueError):
            grow(card)
