"""Regression tests for the geometric claim and budget controls."""
import json
from itertools import product
from pathlib import Path
import unittest

from . import frontier as f
from .frontier_cost import attainable, cover, switching
from .frontier_plot import draw

HERE = Path(__file__).parent


class Frontier(unittest.TestCase):
    def test_scratch(self):
        self.assertEqual(set(range(16))-f.OLD,{6,9})
        self.assertEqual(set(f.closure()),f.OLD)
        for state,x in product(range(2),repeat=2):
            scratch = f.step(14,state,x)
            state2 = f.step(7,state,x)
            self.assertEqual(f.step(8,state2,scratch),state^x)

    def test_three_cubes(self):
        old,routes = f.classes(3)
        diagonal = 255^((1<<0)|(1<<6))
        corners = 255^((1<<0)|(1<<7))
        self.assertEqual(f.geometry(diagonal,3),(6,1,1))
        self.assertEqual(f.geometry(corners,3),(6,0,0))
        self.assertEqual(old[diagonal][0],1)
        self.assertNotIn(corners,routes)
        self.assertEqual(f.diagnose(corners,3)["min_prefix_classes"],3)
        for k in range(2,256,2):
            self.assertEqual(f.diagnose(k,3).get("xor_calls"),
                             min((c for c,_ in routes.get(k,[])),default=None))
        self.assertEqual(cover(150,3),2)
        ignored = sum((((i>>2)^i)&1)<<i for i in range(8))
        self.assertEqual(old[ignored][0],1)
        self.assertEqual(cover(ignored,3),1)
        self.assertEqual((HERE/"frontier.svg").read_text(encoding="utf-8"),draw())

    def test_exhaustion(self):
        report = f.report()
        self.assertEqual(json.loads(json.dumps(report)),json.loads((HERE/"frontier.json").read_text()))
        for n in (3,4):
            ordered = f.circuits(n)
            self.assertEqual({k:v for k,v in attainable(n).items() if k and not k&1},
                             {k:v[0] for k,v in ordered.items()})
            for k,(cost,_) in ordered.items():
                self.assertEqual(cover(k,n),cost)
            d = report["sizes"][str(n)]["diagnostics"]
            for key in ("width_errors","price_errors","mixed_prices"):
                self.assertEqual(d[key],0)

    def test_price(self):
        self.assertEqual([v["structural_rescue"] for v in switching(4).values()],
                         [652,310,0,659,566,310])


if __name__=="__main__":
    unittest.main()
