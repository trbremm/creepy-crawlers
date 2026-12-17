"""Exercise the gate search, active lowering and treatment of equal inputs."""
from itertools import combinations, product
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from library.methods import genome, instructions, interpreter, primitive, substrate


class Substrate(unittest.TestCase):
    def test_grid(self):
        supported = []
        for n in range(9):
            for subset in combinations(substrate.GATES, n):
                circuits = substrate.solve(subset)
                if set(circuits) == set(substrate.TARGETS):
                    supported.append(subset)
                    substrate.audit(substrate.Engine({"circuits": circuits}))
        self.assertEqual(len(supported), 38)
        self.assertEqual([s for s in supported if len(s) <= 3], [("add", "less", "select")])
        self.assertEqual(min(len(s) for s in supported if "select" not in s), 5)
        gene = substrate.load()
        self.assertTrue(all(gene["ablations"].values()))
        self.assertEqual(gene["cost"], 12)
        self.assertEqual(sum(map(substrate.size, substrate.solve(substrate.GATES).values())), 8)

    def test_tie_control(self):
        gene = substrate.load()
        # This equally short minimum silently changes the first operand on ties.
        gene["circuits"]["minimum"] = ["select", ["less", "a", "b"], "a", "b"]
        mutant = substrate.Engine(gene)
        self.assertEqual(mutant.ops["minimum"](-0., 0.), -0.)
        self.assertEqual(repr(mutant.ops["minimum"](-0., 0.)), "0.0")
        with self.assertRaisesRegex(ValueError, "minimum"):
            substrate.audit(mutant)
        self.assertEqual(repr(substrate.engine().ops["minimum"](-0., 0.)), "-0.0")

    def test_all_programs(self):
        machine = interpreter.load()
        engine = substrate.engine()
        rows = [(-0., 1.), (4., 4), (0., 1), (-5, 2**65), (-0., 1.)]
        for selector, stages in product(primitive.selectors(), product(*primitive.STAGES)):
            program = interpreter.probe(selector, stages)
            for k in (1, 2, 4):
                expected = interpreter.baseline(machine, program, rows, k)
                actual = engine.execute(machine, program, rows, k)
                self.assertEqual(repr(actual), repr(expected))

    def test_disconnected_replay(self):
        instructions.catalogue.cache_clear()
        instructions.viable.cache_clear()
        interpreter._checked.cache_clear()
        substrate._checked.cache_clear()
        with patch.object(interpreter, "baseline", side_effect=AssertionError), patch.object(
                primitive, "teacher", side_effect=AssertionError), patch(
                "pandora.hive.consult", side_effect=AssertionError):
            self.assertEqual(set(genome.replay()), set(genome.TARGETS))

    def test_missing_and_corrupt(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "substrate.json")
            with patch.object(substrate, "PATH", path), patch.object(
                    interpreter, "PATH", Path(folder, "machine.json")):
                with self.assertRaisesRegex(ValueError, "Missing scalar"):
                    genome.replay()
                with self.assertRaisesRegex(ValueError, "Invalid substrate"):
                    substrate.load(Mock(return_value="bogus"))
                self.assertFalse(path.exists())
                ask = Mock(side_effect=["add", "forward input every"])
                genome.replay(ask)
                self.assertEqual(ask.call_count, 2)
                self.assertEqual(substrate.load()["proposal_loses"], ["sum"])
                genome.replay(ask)
                gene = substrate.load()
                for key, bad in (("cost", 0), ("enabled", []), ("circuits", {"sum": "exec"}),
                                 ("version", "stale"), ("proposal", "exec")):
                    path.write_text(json.dumps({**gene, key: bad}), encoding="utf8")
                    with self.assertRaises(ValueError):
                        genome.replay(ask)
                self.assertEqual(ask.call_count, 2)
