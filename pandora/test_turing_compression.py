import json
import unittest

from mendel import turing
from . import turing_school as bench


class Compression(unittest.TestCase):
    def test_closed_genome(self):
        with self.assertRaises(ValueError):
            turing.packed(11, "arbitrary")
        with self.assertRaises(ValueError):
            turing.grow(dict(turing.packed(11, "count"), policy=[0, 1, 2]))

    def test_frozen_collision(self):
        for seed in bench.SEEDS:
            for name, size in (("ordered", 4), ("count", 3), ("parity", 2)):
                path = bench.SCHOOL.parent / "compression" / f"{seed}-{name}.json"
                receipt = json.loads(path.read_bytes())
                board = turing.grow(receipt["genome"])
                self.assertEqual(len(receipt["state"]["report"]), size)
                gap = bench.case(8, 1, "gap", 1)
                reverse = dict(gap, missing=0, residual=8)
                out, = bench.worker(board, [dict(saved=receipt["state"], trials=[gap, reverse])])
                self.assertEqual(out["rows"], receipt["reports"][:2])
                if name != "parity":
                    a, b = out["rows"]
                    self.assertEqual([a["before"], a["after"]], [False, True])
                    self.assertEqual([b["before"], b["after"]], [True, False])
                    self.assertEqual(a["report"]["loads"] == b["report"]["loads"], name == "count")
