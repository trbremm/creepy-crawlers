"""Regression for the finite schedule only. Live replay requires PyTorch."""
import json
from pathlib import Path
import unittest

from volumes.calculus import fold, graph, witness
from .relative import model, experiment


class Relative(unittest.TestCase):
    def test_graphs(self):
        actual = experiment()
        expected = json.loads(Path(__file__).with_name("relative.json").read_text())
        self.assertEqual(json.loads(json.dumps(actual)), expected)
        for key, row in actual.items():
            actor, hunger, mode = key.split("/")
            split = actor == "distinct" and hunger == "independent"
            self.assertEqual(row["states"], {"relative": 4 if split else 2,
                                              "mixed": 4, "absolute": 3}[mode])

    def test_target(self):
        for visible in (False, True):
            for swap in (False, True):
                v, oracle = model(True, True, swap, "11", "relative", True, visible)
                reduced = fold(v, "output").vertex
                self.assertIsNone(witness(reduced, oracle))
                self.assertEqual(len(graph(reduced)), 4 if visible else 2)
                for cue in ("it", "other"):
                    trace = reduced.run([("stop", "it", "000"), ("resume", cue, "000")])
                    self.assertEqual(trace, (0, 2 if visible and cue == "it" else 1))
