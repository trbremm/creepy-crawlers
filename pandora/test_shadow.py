import unittest

from volumes.portable import FieldRunner
from .shadow import dna, node


class ShadowTests(unittest.TestCase):
    def test_closed(self):
        for changes in (dict(eligibility_ms=True),dict(move="away"),dict(cloud=4),
                        dict(plasticity=float("nan")),dict(contraction=-1)):
            with self.assertRaises(ValueError):
                dna.write(**changes)
        with self.assertRaises(ValueError):
            dna.grow(dict(format="frankenbolt-v1"))
        dna.check()

    def test_siblings(self):
        a,b = [dna.grow(dna.write(eligibility_ms=t)) for t in (900,120)]
        self.assertNotEqual(a["body"].pop("tag"), b["body"].pop("tag"))
        self.assertEqual(a,b)

    def test_live_field(self):
        for seed in range(1,4):
            board=dna.grow(dna.write(cloud=seed))
            reference=FieldRunner(board)
            samples=[[[.05,.03],[.1,0]],[[.04,-.01],[-.1,.2]],[[0,0],[0,0]]]*8
            actual=node(operation="field",boards=[board],samples=samples)
            for (travel,probe), result in zip(samples,actual,strict=True):
                expected=reference.step(dict(travel=travel,probe=probe))["response"]
                for x,y in zip(expected,result,strict=True):
                    self.assertAlmostEqual(x,y,places=12)

