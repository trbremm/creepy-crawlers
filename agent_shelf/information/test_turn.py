import json
import unittest
from itertools import permutations
import numpy as np
import turn as t


class TestTurn(unittest.TestCase):
    def test_freeze(self):
        manifest = json.loads((t.ROOT / "frozen.json").read_text())
        school, _, _ = t.load(t.ROOT, "school")
        self.assertEqual(t.fit(np.array(list(school.values()))), manifest["heads"])
        self.assertEqual(manifest["reader"], t.TREE)
        self.assertTrue(set(t.o.ABC).isdisjoint(sum(t.TEST, ())))
        self.assertEqual(len(set(t.cues([t.o.ABC]+t.TEST)+t.probes([t.o.ABC]+t.TEST))), 378)

    def test_live_interface(self):
        heads = json.loads((t.ROOT / "frozen.json").read_text())["heads"]
        bank, scores, _ = t.load(t.ROOT, "fresh")
        failures = []
        for g in t.TEST:
            for names in permutations(g):
                for i in range(3):
                    for x in t.o.CUBE:
                        p = t.o.scene(names, x, i)
                        self.assertEqual(t.mask(p), t.o.scene(names, (0,0,0), i))
                        calls = []
                        def lookup(q):
                            calls.append(q)
                            return scores[q]
                        j, y = t.respond(p, bank, lookup, heads)
                        self.assertEqual(j, i)
                        order = (names[i-1], names[i], names[i-2])
                        self.assertEqual(calls, [t.o.scene(order, (1,x[i],c)) for c in (0,1)])
                        if y != x[i]:
                            failures.append((order,x[i]))
        self.assertEqual(failures, [(("root_tip","leaf","leaf_tip"),1)]*12)

    def test_span_pooling(self):
        # Unequal name lengths must not create a preference on uniform attention.
        p = t.o.scene(t.TEST[-1], (0,0,0), 2)
        spans = t.spans(p, [(i,i+1) for i in range(len(p))])
        self.assertEqual(["".join(p[i] for i in row) for row in spans],
                         ["leaf", "leaf_tip", "root_tip", "root_tip"])
        np.testing.assert_allclose(t.features(np.ones((1,1,len(p),len(p))), spans), 1/3)


if __name__ == "__main__":
    unittest.main()
