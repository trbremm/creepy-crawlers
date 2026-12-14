"""Two equivalent wires diverge after an edit, even with the brake intact."""
import unittest

from .test_robot import example, replay


class Steering(unittest.TestCase):
    def test_internal_edit(self):
        for tree, start, end in [
            ("II", 1, -1), ("XX", 1, -1),
            ("ZI", 1, 1), ("ZX", -1, -1),
            ("HI", -1, -1), ("HX", 1, 1),
        ]:
            with self.subTest(tree=tree):
                dna = example()
                push = next(g for g in dna["genes"] if g["id"] == "push")
                dna["genes"].append(dict(id="seam", part="relation",
                                         inputs={"bit": push["inputs"]["reverse"]},
                                         params={"tree": list(tree)}))
                push["inputs"]["reverse"] = "seam.answer"
                speed = {1: "18/25", -1: "-18/25"}
                checks = dna["cases"][0]["checks"]
                checks[0]["equals"], checks[-1]["equals"] = speed[start], speed[end]
                for crossing in (True, False):
                    rows = [dict(x_m=3 if crossing and t == 3 else 1, park=t == 8)
                            for t in range(17)]
                    actual = [r["drive_mps"] for r in replay(dna, rows)]
                    expected = [speed[start]] + ["0"] * 15 + [speed[end if crossing else start]]
                    self.assertEqual(actual, expected, (tree, crossing))
