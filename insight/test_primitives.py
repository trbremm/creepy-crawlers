"""Controls for joint discovery and replay without the old gap reader."""
import json
import unittest
from unittest.mock import patch

from pandora.primitive_search import learn, run, unique
from pandora.recipe_hive import execute
from . import ROOT, catalog, load, Shelf
from . import growth as g, transfer as t


class Discovery(unittest.TestCase):
    def test_new_question(self):
        report = learn([([3,5],15), ([-1,2],-2), ([2,-3],-6), ([-4,-3],12)])
        self.assertEqual(run(unique(report), (13,-7)), -91)

    def test_contradiction_and_no_code_execution(self):
        trial = learn([([2,7],5), ([2,7],9)])
        with self.assertRaises(ValueError):
            unique(trial)
        for bad in (True, 9, ["import",0], ["div",0,1], ["prior",0,1]):
            with self.assertRaises(ValueError):
                run(bad, (1,0))

    def test_clock_cannot_decide(self):
        trials = t.calibration()
        self.assertEqual(trials, json.loads(json.dumps(trials)))
        self.assertEqual(trials["clock"]["status"], "ambiguous")
        with self.assertRaises(ValueError):
            unique(trials["clock"])
        parents = trials["clock"]["survivors"]
        self.assertEqual(len(parents), 4)
        self.assertEqual({run(code, (11,4)) for code in parents}, {-7,7})
        joint = trials["joint"]
        self.assertEqual(trials["without_parent"], "missing")
        self.assertEqual(learn(joint["rows"][:1], parents)["status"], "ambiguous")
        pair = unique(joint)["parent"]
        self.assertEqual(run(pair, (-9,-14)), -5)
        self.assertEqual(run(pair, (1.25,4.75)), 3.5)


class Transfer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = catalog(ROOT)
        record = load(g.GROWN)
        cls.shelf = Shelf(cls.entries, g.combine(ROOT, load(g.BASE), record))
        cls.ops = t.operators(record["proofs"]["heading"]["discovery"])

    def test_replay_without_teacher_or_hive(self):
        with patch("autobrain.dna.parity.gaps", side_effect=AssertionError), \
                patch("mendel.heading.axes", side_effect=AssertionError), \
                patch("pandora.recipe_hive.worker", side_effect=AssertionError):
            clock = g.replay(self.shelf, "gaps", "grown-spacing", self.ops)
            forecast = g.replay(self.shelf, "heading", "grown-network", self.ops)
            self.assertIs(clock["pair"], forecast["pair"])
            self.assertEqual(execute(clock, cells=12, slow=True)["gaps"], [13]*4)
            self.assertEqual(len(execute(forecast, **t.context(3))["heading"]), 6)

    def test_identity_survives_cut(self):
        # The remaining unsigned adapter has the same file, output and ports.
        for cut in ("arrows", "pair"):
            with self.assertRaisesRegex(ValueError, "Unknown"):
                g.replay(self.shelf, "heading", "grown-network",
                         [op for op in self.ops if op.name != cut])

    def test_unsigned_passes_clock_but_fails_heading(self):
        ops = [op if op.output != "pair" else
               t.Supplier(op.name, op.source, "pair", (), lambda ctx: lambda a,b:abs(b-a))
               for op in self.ops]
        clock = g.replay(self.shelf, "gaps", "grown-spacing", ops)
        self.assertEqual(t.s.verify_clock(clock)["cut_only_initial"], 5)
        forecast = g.replay(self.shelf, "heading", "grown-network", ops)
        with self.assertRaisesRegex(ValueError, "axes"):
            t.check(forecast)
