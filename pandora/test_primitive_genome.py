"""Cold synthesis and held-out comparisons against the original trace operations."""
from itertools import product
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from library.methods import adversary, genome, measure, primitive


class Primitive(unittest.TestCase):
    def test_short_traces(self):
        programs = primitive.replay()
        for name, grid in primitive.GRIDS.items():
            for strength in grid:
                for size in range(6):
                    for sequence in product(((1., 2.), (-3., 2**49), (.25, -.5)), repeat=size):
                        rows = list(sequence)
                        expected = primitive.reference(rows, name, strength)
                        actual = primitive.run(programs[name], rows, strength)
                        self.assertEqual(actual, expected, (name, strength, sequence))
                        self.assertEqual(rows, list(sequence))

    def test_nested_cold_repair_then_offline(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            with patch.object(genome, "SHELF", root), patch.object(primitive, "SHELF", root/"ops"):
                ask = Mock(side_effect=["raw signed mean identity", "swap negate", "trim loop",
                                        *(["append times cap"] * len(primitive.GRIDS)), "replace"])
                result = measure([[0, -3]], method="bias", grow=True, ask=ask)
                self.assertEqual(result["result"]["value"], -3)
                self.assertEqual(len(list((root/"ops").glob("*.json"))), 8)
                self.assertEqual(ask.call_count, 12)
                ask.side_effect = AssertionError("Unexpected call on replay")
                self.assertEqual(result, measure([[0, -3]], method="bias", grow=True, ask=ask))
                path = root/"ops/echo.json"
                gene = json.loads(path.read_text(encoding="utf8"))
                self.assertNotEqual(gene["proposal"], gene["stages"])
                for key, bad in (("selector", ["drop", "last"]), ("stages", ["exec"]),
                                 ("name", "trim"), ("version", "stale")):
                    path.write_text(json.dumps({**gene, key: bad}), encoding="utf8")
                    with self.assertRaisesRegex(ValueError, "primitive|Primitive"):
                        genome.load("bias", ask)
                path.unlink()
                with self.assertRaisesRegex(ValueError, "Missing primitive"):
                    genome.load("bias")
                with self.assertRaisesRegex(ValueError, "Invalid hive"):
                    genome.load("bias", Mock(return_value="bogus"))
                self.assertFalse(path.exists())

    def test_independent_execution(self):
        programs = primitive.replay()
        rows = [(0, 1), (2, 3), (0, 1), (0, 1)]
        with patch.object(primitive, "reference", side_effect=AssertionError):
            self.assertEqual(adversary.mutate(rows, "trim", 1, programs), rows[:-1])
            self.assertEqual(adversary.mutate(rows, "unique", 0, programs), rows[:2])
            self.assertEqual(adversary.challenge(rows, "loop", 2, programs), rows+rows[:2])
            with self.assertRaises(ValueError):
                adversary.challenge(rows, "stretch", 999999, programs)

    def test_short_prefix_shortcut(self):
        # A false selector agrees on all examples where k exceeds trace length.
        for name in ("clip", "shift"):
            wrong = {**primitive.load(name), "selector": ["keep", "prefix"]}
            for rows, k in primitive.examples(name, False):
                self.assertEqual(primitive.run(wrong, rows, k), primitive.reference(rows, name, k))
            with self.assertRaisesRegex(ValueError, "failed replay"):
                primitive.verify(name, wrong)

    def test_failed_holdout_is_not_shelved(self):
        original = primitive.reference

        def broken(rows, name, k):
            return [(99, 99)] if not rows else original(rows, name, k)

        with tempfile.TemporaryDirectory() as folder, patch.object(primitive, "SHELF", Path(folder)):
            with patch.object(primitive, "reference", side_effect=broken):
                with self.assertRaisesRegex(ValueError, "failed replay"):
                    primitive.load("echo", Mock(return_value="prepend times copy"))
            self.assertFalse(list(Path(folder).iterdir()))
