"""Cold synthesis, offline replay, independent controls and a live research trace."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

from library.methods import genome, measure, menu
from pandora.toy import ROOT


class Growth(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        shelf = patch.object(genome, "SHELF", Path(folder.name))
        shelf.start()
        self.addCleanup(shelf.stop)

    def test_request_repair_and_reuse(self):
        rows = [[0, 3], [0, -4]]
        self.assertNotIn("rmse", menu())
        self.assertFalse(menu(grow=True)["rmse"]["saved"])
        with self.assertRaisesRegex(ValueError, "Missing method"):
            measure(rows, method="rmse")
        ask = Mock(side_effect=["rmse", "raw absolute mean identity", "swap same", "clip shift"])
        cold = measure(rows, goal="root mean square error", grow=True, ask=ask)
        self.assertEqual(ask.call_count, 4)
        self.assertAlmostEqual(cold["result"]["value"], 12.5**.5)
        self.assertNotEqual(cold["result"]["proposal"], cold["result"]["recipe"])
        self.assertTrue(menu()["rmse"]["saved"])
        warm = measure([[1, 4], [2, 5]], method="rmse", grow=True, ask=ask)
        self.assertEqual(warm["result"]["value"], 3)
        self.assertEqual(ask.call_count, 4)
        self.assertEqual(genome.replay()["rmse"], cold["result"]["recipe"])

    @patch("pandora.hive.consult", side_effect=["bias", "raw signed mean identity", "swap negate", "unique echo", "direct"])
    def test_nested_growth(self, ask):
        from pandora.research_toy import research_compiler
        compiler = research_compiler(True)
        compiler.shelf = genome.SHELF / "compiler"
        compiler.lower("math.floor", ["x"])
        evidence = json.loads(ask.call_args_list[-1].args[1])["measurement"]
        self.assertEqual(evidence["method"], "bias")
        self.assertAlmostEqual(evidence["result"]["value"], -.25)
        self.assertIn("bias", genome.replay())
        self.assertEqual(compiler.rules["math.floor-1"]["family"], "direct")

    def test_reject(self):
        path = genome.path_for("bias")
        for reply in ("raw eval mean identity", "bogus"):
            with self.assertRaises(ValueError):
                measure([[0, 3]], method="bias", ask=Mock(return_value=reply), grow=True)
            self.assertFalse(path.exists())
        with patch.object(genome, "holdout", return_value=[[(1, 4)]]), patch.object(
                genome, "reference", side_effect=lambda n, rows: 0 if rows == [(1, 4)] else
                sum(y-x for x,y in rows)/len(rows)):
            with self.assertRaisesRegex(ValueError, "replay"):
                measure([[0, 3]], method="bias", ask=Mock(return_value="raw signed mean identity"), grow=True)
        self.assertFalse(path.exists())

    def test_tampering(self):
        path = genome.path_for("bias")
        gene = genome.grow("bias", Mock(side_effect=["raw signed mean identity", "swap negate", "truncate stretch"]))
        for key, value in (("name", "spread"), ("recipe", ["raw", "eval", "mean", "sqrt"]),
                           ("recipe", ["raw", "square", "mean", "sqrt"])):
            path.write_text(json.dumps({**gene, key: value}), encoding="utf8")
            with self.assertRaises(ValueError):
                measure([[0, 1]], method="bias", grow=True, ask=Mock(side_effect=AssertionError))

    def test_distinct(self):
        for name in genome.TARGETS:
            matches = [r for r in genome.product(*genome.STAGES) if genome.matches(name, r, genome.TRAIN)]
            self.assertEqual(len(matches), 1)
            self.assertTrue(genome.matches(name, matches[0], genome.holdout()))
        self.assertTrue(all(rows not in genome.TRAIN for rows in genome.holdout()))


class Saved(unittest.TestCase):
    def test_constant_offset(self):
        self.assertEqual(measure([[0, .1]]*3, method="spread")["result"]["value"], 0)

    def test_trace(self):
        with patch.object(sys, "path", [str(ROOT / "volumes"), *sys.path]):
            from leaky_funnel_probe import lead_trace
        import numpy as np
        state = 0.
        rows = []
        for tick in range(36):
            state = float(lead_trace(state, True, .9 if tick < 18 else 1.))
            rows.append([0., state])
        self.assertEqual(set(genome.replay()), set(genome.TARGETS))
        for name, reference in (("spread", np.std), ("bias", np.mean),
                                ("rmse", lambda a: np.sqrt(np.mean(a**2)))):
            for sample in (rows[:18], rows[18:]):
                value = measure(sample, method=name)["result"]["value"]
                other = measure([r[::-1] for r in sample], method=name)["result"]["value"]
                self.assertAlmostEqual(value, reference(np.array(sample)[:, 1]))
                self.assertAlmostEqual(other, -value if name == "bias" else value)
