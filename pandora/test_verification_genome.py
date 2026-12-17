"""Challenge the grown laws and the verifier that accepts them."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from library.methods import genome, measure, verification as laws


class Verification(unittest.TestCase):
    def test_blind_spots(self):
        original = genome.run
        for name, recipe in genome.replay().items():
            for held in (False, True):
                for fault, mutant in laws.controls(lambda rows: original(recipe, rows), held).items():
                    with self.subTest(name=name, fault=fault), patch.object(
                            genome, "run", lambda recipe, rows: mutant(rows)):
                        self.assertTrue(genome.matches(name, recipe, genome.TRAIN))
                        self.assertTrue(genome.matches(name, recipe, genome.holdout()))
                        with self.assertRaisesRegex(ValueError, "failed verifier law"):
                            genome.load(name)

    def test_distinct(self):
        train = list(laws.fixtures(False))
        challenge = list(laws.fixtures(True))
        self.assertTrue(all(rows not in train for rows in challenge))
        for name, recipe in genome.replay().items():
            gene = laws.check(name, recipe)
            self.assertEqual(gene["laws"]["swap"], "negate" if name == "bias" else "same")
            self.assertEqual(gene["laws"].get("offset"), {"bias": "plus3", "spread": "same"}.get(name))

    def test_grow_repair_replay(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(genome, "SHELF", Path(folder)):
            ask = Mock(side_effect=["raw signed mean identity", "swap twice", "negate", "unique echo"])
            rows = [[0, 3], [0, -4]]
            measure(rows, method="bias", grow=True, ask=ask)
            evidence = json.loads(ask.call_args_list[2].args[1])
            self.assertTrue(all(a == -b for a, b in evidence["measurements"]))
            path = Path(folder, "verification/bias.json")
            gene = json.loads(path.read_text(encoding="utf8"))
            self.assertEqual(gene["revision"], "negate")
            measure(rows, method="bias", grow=True, ask=ask)
            self.assertEqual(ask.call_count, 4)
            for key, value in (("name", "rmse"), ("laws", {}), ("proposal", ["exec", "twice"]),
                               ("laws", {**gene["laws"], "swap": "same"})):
                path.write_text(json.dumps({**gene, key: value}), encoding="utf8")
                with self.assertRaises(ValueError):
                    genome.load("bias", ask)
            path.unlink()
            with self.assertRaisesRegex(ValueError, "Missing verifier"):
                genome.load("bias")
            genome.replay(Mock(return_value="swap negate"))
            self.assertTrue(path.exists())

    def test_unqualified_check_never_saved(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(genome, "SHELF", Path(folder)):
            with patch.object(laws, "controls", lambda reference, held: {"undetected": reference}):
                with self.assertRaisesRegex(ValueError, "missed control"):
                    measure([[1, 2]], method="rmse", grow=True,
                            ask=Mock(side_effect=["raw square mean sqrt", "swap same"]))
            self.assertFalse(list(Path(folder).rglob("*.json")))
