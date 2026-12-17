"""Regression for the join payload and, with the school present, the learned parser."""
import os
from pathlib import Path
import unittest

from library.methods import chomsky_trace as bridge

ROOT = Path(__file__).resolve().parents[1]
SCHOOL = Path(os.environ.get("CHOMSKY_SCHOOL", ROOT)).resolve()


class ChomskyTrace(unittest.TestCase):
    def test_same_tree_distinct_payloads(self):
        tree = [2, 0, [4, [7, 1]], 2, [12, 3], [14, 4]]
        for op in bridge.JOINS:
            words = ["keep", "first", op, "once", "copy"]
            self.assertEqual(bridge.scan(words), ["keep", "first", "join", "once", "copy"])
            self.assertEqual(bridge.decode(words, tree),
                             dict(selector=["keep", "first"], stages=[op, "once", "copy"]))

    def test_bad_positions_and_payloads(self):
        words = ["keep", "first", "append", "once", "copy"]
        good = [2, 0, [4, [7, 1]], 2, [12, 3], [14, 4]]
        for pos in (0, 1, 3, -1, True):
            with self.assertRaises(ValueError):
                bridge.decode(words, [*good[:3], pos, *good[4:]])
        for bad in (words+["cap"], ["keep","first","join","once","copy"],
                    ["keep","first","unknown","once","copy"]):
            with self.assertRaises(ValueError):
                bridge.decode(bad, good)

    def test_school(self):
        if "CHOMSKY_SCHOOL" not in os.environ and not (SCHOOL / "pandora/chomsky_school.py").is_file():
            self.skipTest("Set CHOMSKY_SCHOOL to the specialist checkout for the three-seed exam")
        report = bridge.bench(SCHOOL)
        self.assertEqual((report["programs"], report["syntax_forms"], report["incomplete"]),
                         (918, 306, 102))
        a, b = (0, 7), (1, 3)
        self.assertEqual(report["witness"], dict(replace=[a], prepend=[a,a,b], append=[a,b,a]))
