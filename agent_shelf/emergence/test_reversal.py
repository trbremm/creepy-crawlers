"""Independent scalar replay of the selected two-step failure. Standard library only."""
import json
from itertools import product
from math import dist, exp, tanh
from pathlib import Path
import unittest

from .plot import draw

HERE = Path(__file__).parent


def read(name):
    return json.loads((HERE/(name+".json")).read_text())


def runner(net):
    p = net["state"]
    xyz = [[v+.15*tanh(m) for v,m in zip(a,b)] for a,b in zip(p["anchor"],p["move"])]
    weights = [[w*exp(-1.6*dist(xyz[i],xyz[j])**2) for w,j in zip(row,p["near"][i])]
               for i,row in enumerate(p["raw"])]

    def step(state,bit):
        return [tanh(sum(w*state[j] for w,j in zip(row,p["source"][i]))
                     +p["bias"][i]+p["drive"][i]*(2*bit-1)) for i,row in enumerate(weights)]

    def end(bits,state=None):
        h = [0.]*len(xyz) if state is None else state
        for bit in bits:
            h = step(h,bit)
        return h,sum(w*v for w,v in zip(p["read"],h))+p["offset"]
    return end


class Reversal(unittest.TestCase):
    def test_midpoint(self):
        for net in read("long"):
            if net["tag"]!="staged" or net["seed"] not in (442,446):
                continue
            end = runner(net)
            a,b = (end(history)[0] for history in [(0,0,1),(0,1,0)])
            mid = [(x+y)/2 for x,y in zip(a,b)]
            self.assertGreater(end([],mid)[1],0)
            for n in (1,2):
                for suffix in product((0,1),repeat=n):
                    sign = (-1)**sum(suffix)
                    for h in (a,b):
                        self.assertGreater(end(suffix,h)[1]*sign,0)
                    self.assertEqual(end(suffix,mid)[1]*sign>0,net["seed"]==442 and n==1)

    def test_counts(self):
        self.assertEqual(len(read("scout")),8)
        self.assertEqual(len(read("replication")),24)
        self.assertEqual(len(read("long")),12)
        for seed in ("442","446"):
            self.assertEqual([v["correct"] for v in read("edge")[seed]],[4096,0,4096])

    def test_figure(self):
        self.assertEqual(draw(read("sheets")),(HERE/"sheets.svg").read_text(encoding="utf-8"))

    def test_matched_degrees(self):
        for net in read("replication"):
            p = net["state"]
            self.assertEqual(sorted(sum(p["source"],[])),sorted(sum(p["near"],[])))
            for i,src in enumerate(p["source"]):
                self.assertNotIn(i,src)
                self.assertEqual(len(set(src)),len(src))
