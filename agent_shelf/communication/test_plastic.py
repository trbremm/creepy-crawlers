import unittest

from .fringes import compile_contexts, grow, route, stream, weights
from .plastic import branches, example, probes, schedule, select
from .transition import info, spectrum


class Plastic(unittest.TestCase):
    def test_selective_retention(self):
        for order in range(2):
            rows, change = schedule(order)
            self.assertFalse(branches(rows))
            rows.extend(change[1::-1] + change[2:])
            self.assertEqual(branches(rows), {"vep"})
            kept, trace = select(rows, "F", 4, order)
            self.assertEqual(len(kept), 4)
            self.assertEqual({r[1] for r in kept if r[2] == "vep"}, {"day", "night"})
            self.assertEqual({r[2] for r in kept}, {"vep", "nif", "zul"})
            self.assertNotEqual(kept, select(rows, "G", 4, order)[0])
            self.assertFalse(set(map(example, kept)) & set(map(example, probes(True, True))))

    def test_matching_weights(self):
        for n in (1, 10, 384):
            total = sum(weights(n, "zeta"))
            self.assertLess(total, 1)
            for mode in ("uniform", "exp"):
                self.assertAlmostEqual(total, sum(weights(n, mode)))

    def test_recursive_admission(self):
        data = stream(11)
        chain = grow(data[:384], data[384:512], "uniform")
        self.assertEqual([r["gate"] for r in chain], [None, 0, 1, 2])
        for child, parent in zip(chain[1:], chain):
            self.assertLess(set(child["birth_examples"]), set(parent["birth_examples"]))
        self.assertEqual(len(grow(data[:384], [], "uniform")), 1)
        self.assertTrue(all(chain[route(chain, r)]["column"] == r[-1] for r in data[512:]))
        self.assertEqual(len(grow(data[:384], data[384:512], "zeta")), 1)
        self.assertEqual(len(compile_contexts(chain, data)), 4)
        self.assertEqual(len(grow(data[:384], data[384:512], "uniform", cap=1)), 2)

    def test_information(self):
        self.assertEqual(info([0, 1], [1, 0]), 1)
        self.assertEqual(info([1, 1], [1, 0]), 0)
        data = spectrum(201)
        self.assertGreater(
            data["inside"]["metrics"][1]["bits"], data["global"]["metrics"][1]["bits"]
        )
