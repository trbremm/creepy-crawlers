"""Cold replay, intervention and refusal tests for the generated shelf."""
from dataclasses import replace
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from insight import ROOT, Shelf, catalog, load, scan
from insight import growth as g, suppliers as s
from pandora.recipe_hive import Supplier, compose, execute, investigate


class Hive(unittest.TestCase):
    def test_new_diamond(self):
        calls = []
        leaf = Supplier("one", "fixture", "value", (), lambda c: calls.append(1) or c["n"])
        ops = [leaf, replace(leaf, name="two", apply=lambda c: 2),
               Supplier("incr", "fixture", "x", ("value",), lambda c, x: x+1),
               Supplier("double", "fixture", "y", ("value",), lambda c, x: x*2),
               Supplier("sum", "fixture", "total", ("x","y"), lambda c, x, y: x+y)]
        plans = list(compose("total", ops))
        self.assertEqual(len(plans), 2)
        self.assertEqual([execute(plan, n=5)["total"] for plan in plans], [16, 7])
        self.assertEqual(calls, [1])

    def test_missing_and_cycle(self):
        self.assertFalse(list(compose("gaps", [op for op in s.OPS if op.output != "ring"])))
        loop = Supplier("loop", "fixture", "a", ("a",), None)
        self.assertFalse(list(compose("a", [loop])))
        self.assertEqual(investigate({}, {})["status"], "missing")

    def test_tie_and_unasked_conflict(self):
        a = dict(start=1, end=2)
        self.assertEqual(investigate({"x":a,"y":a}, a)["status"], "ambiguous")
        # A unique candidate after the first question can still be wrong.
        b = dict(start=0, end=2)
        self.assertEqual(investigate({"x":a,"y":b}, dict(start=1, end=3))["status"], "conflict")
        self.assertEqual(investigate({"x":a,"y":b}, b)["candidates"], ["y"])


class Growth(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = catalog(ROOT)
        cls.base = load(g.BASE)

    def test_rebuild(self):
        record = g.grow()
        self.assertEqual(record, load(g.GROWN))
        self.assertEqual(record["proofs"]["player"]["control"]["fresh_ticks"], 24)
        self.assertTrue(record["proofs"]["player"]["control"]["writer_equal"])
        self.assertIn("fit", record["recipes"]["grown-player"]["requires"])
        self.assertNotIn("fit", record["recipes"])
        self.assertEqual(len(record["proofs"]["player"]["studies"]), 2)
        self.assertEqual(record["proofs"]["gaps"]["control"]["cut_only_initial"], 5)

    def test_wrong_only_supplier(self):
        available = [op for op in s.OPS if op.name != "lag"]
        with self.assertRaisesRegex(ValueError, "conflict"):
            g.select("gaps", available, self.base, self.entries)

    def test_disable_and_preserve_unrelated(self):
        before = {r["id"]:r for r in scan(base_only=True)["studies"]}
        after = {r["id"]:r for r in scan()["studies"]}
        changed = {k for k in before if before[k] != after[k]}
        self.assertEqual(changed, set(load(g.GROWN)["studies"]))
        for key in changed:
            self.assertEqual(before[key]["reuse"]["status"], "unmapped")
            self.assertEqual(after[key]["reuse"]["status"], "mapped")
            self.assertEqual(before[key]["reader"], after[key]["reader"])
            self.assertTrue(after[key]["review"])

    def test_corrupt_or_stale(self):
        book = load(g.GROWN)
        book["recipes"]["grown-pulse"]["operation"] = "not-a-supplier"
        with self.assertRaises(ValueError):
            g.combine(ROOT, self.base, book)
        with patch.object(g, "fingerprint", return_value={}):
            with self.assertRaisesRegex(ValueError, "Stale"):
                g.combine(ROOT, self.base, load(g.GROWN))

    def test_wrong_replay_edge(self):
        book = g.combine(ROOT, self.base, load(g.GROWN))
        book["recipes"]["grown-pulse"]["requires"] = {"grown-lattice": "grid"}
        with self.assertRaisesRegex(ValueError, "Unknown"):
            g.replay(Shelf(self.entries, book), "gaps", "grown-intervals", s.OPS)

    def test_keep_old_shelf(self):
        with tempfile.TemporaryDirectory() as home:
            path = Path(home)/"derived.json"
            record = load(g.GROWN)
            g.publish(record, path)
            previous = path.read_bytes()
            g.publish(record, path)
            self.assertEqual(path.read_bytes(), previous)
            record["studies"].pop("slow-link")
            with self.assertRaisesRegex(ValueError, "drop"):
                g.publish(record, path)
            self.assertEqual(path.read_bytes(), previous)

    def test_disagreeing_restart(self):
        with patch.object(g, "grow", return_value=load(g.GROWN)), \
                patch.object(g.subprocess, "check_output", return_value="changed"), \
                patch.object(g, "publish") as publish:
            with self.assertRaisesRegex(ValueError, "Fresh process"):
                g.run(False)
            publish.assert_not_called()
