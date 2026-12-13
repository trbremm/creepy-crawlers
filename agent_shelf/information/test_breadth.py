"""Independent decoder and geometry controls, runnable from the project root."""
from itertools import combinations
import json
from pathlib import Path
import unittest

from . import breadth as b
from . import leaf_geometry as geo
from .leaf_lab import search

HERE = Path(__file__).parent


class LeafStudy(unittest.TestCase):
    def test_sweep(self):
        actual = json.loads(json.dumps(b.run()))
        self.assertEqual(actual,json.loads((HERE/"breadth.json").read_text()))
        self.assertEqual(actual["pair_count"],8001)
        self.assertEqual(actual["update_closed"],7)
        self.assertEqual(actual["horizons"]["once"]["first"],dict(score=3,leaves=["L"]))
        self.assertEqual(len(actual["horizons"]["once"]["winners"]),2)
        for key,row in actual["roles"].items():
            self.assertEqual(row["leaves"],[key[0]])

    def test_zeta_against_decoders(self):
        for events in b.EDITS.values():
            req = {k:b.requirement(f,events) for k,f in b.FAMILY.items()}
            for a,c in combinations(b.CUTS,2):
                code = b.encoder(a,c)
                expected = tuple(k for k,f in b.FAMILY.items() if b.decode(code,f,events) is not None)
                self.assertEqual(b.up(b.distinctions(code),req),expected)

    def test_extension_without_cut_counting(self):
        # Exhaustively try small goal sets against each first cut and partner.
        for mode,op in (("flip",int.__xor__),("clear",lambda x,m:x&~m),("set",int.__or__)):
            rows = {f:[tuple(b.bit(f,op(x,m)) for m in (0,4,2,1)) for x in b.WORLDS]
                    for f in b.CUTS}
            feasible = {f:r for f,r in rows.items() if len(set(r))<=4}
            reach = {}
            for h in b.CUTS:
                possible = set()
                for g in b.CUTS:
                    cells = {}
                    for x,m in enumerate(b.encoder(h,g)):
                        cells.setdefault(m,[]).append(x)
                    for f in feasible.keys()-possible:
                        if all(len({rows[f][x] for x in xs})==1 for xs in cells.values()):
                            possible.add(f)
                reach[h] = len(possible)
            r = geo.measures(3,mode)
            self.assertEqual(max(reach.values()),r["through"])
            self.assertEqual([hex(f) for f,v in reach.items() if v==r["through"]],r["top_hex"])

    def test_geometry(self):
        actual = json.loads(json.dumps(geo.run()))
        self.assertEqual(actual,json.loads((HERE/"leaf-geometry.json").read_text()))
        for n in (3,4):
            flip,clear,high = [r for r in actual if r["n"]==n]
            points = (1<<n)-1
            self.assertEqual(flip["changed_partitions"],0)
            self.assertTrue(flip["same_goals"] and flip["same_reach"])
            self.assertEqual(len(flip["lines"]),points*(points-1)//6)
            self.assertEqual(flip["through"],1+3*(points-1))
            self.assertEqual(clear["classes"],high["classes"])
            self.assertEqual(clear["through"],high["through"])
            self.assertEqual(clear["through"],clear["and_reach"])
            self.assertEqual(high["through"],high["or_reach"])
            self.assertGreater(clear["no_constants"]["through"],clear["no_constants"]["and_reach"])
            self.assertEqual(clear["changed_partitions"],3 if n==3 else 30)
            self.assertEqual(clear["entropy_nano"]["through"],clear["entropy_nano"]["and_reach"])

    def test_cognitive_counterexamples(self):
        # During obstruction the two policies that require a pause agree.
        for key in ("pause","both"):
            self.assertEqual(b.scene(4)[1]["answers"][key],b.scene(6)[1]["answers"][key])
        self.assertNotEqual(b.scene(4)[2]["answers"]["both"],b.scene(6)[2]["answers"]["both"])
        self.assertEqual(b.scene(6)[1]["answers"]["both"],0)
        code = b.encoder(b.L,b.M&b.B)
        self.assertIsNotNone(b.decode(code,b.L,b.EDITS["once"]))
        self.assertFalse(b.stable(code,[lambda x:x^2]))
        self.assertEqual(search(b.FAMILY,"flip",0)["winners"],["L"])
        self.assertEqual(search(b.FAMILY,"flip",0,b.M)["top"],3)
        self.assertEqual(len(search(b.FAMILY,"flip",0,b.M)["routes"]),2)
        self.assertEqual(search({b.name(f):f for f in b.CUTS},"clear",1)["top"],19)
