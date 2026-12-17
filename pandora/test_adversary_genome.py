"""Regression, transfer and rejection tests for numerical adversary genomes."""
from itertools import groupby
import json
from pathlib import Path
import random
import struct
import tempfile
import unittest
from unittest.mock import Mock, patch

from library.methods import adversary, genome, measure


def quantize(x):
    return struct.unpack("f", struct.pack("f", x))[0] if abs(x) >= 2**41 else x


class Adversary(unittest.TestCase):
    def test_old_suite_and_new_challenges(self):
        original = genome.run
        reports = genome.replay(report="adversaries")
        variants = {
            "tail": lambda rows: rows[-145:],
            "precision": lambda rows: [(quantize(x), quantize(y)) for x, y in rows],
            "adjacent": lambda rows: [key for key, _ in groupby(rows)],
            "drop_first": lambda r: r[1:] if len(r) > 1 and r[0] == r[-1] else r,
        }
        for name, info in genome.replay(report=True).items():
            suite = reports[name]["challenges"]
            self.assertEqual(set(suite), set(adversary.FAULTS))
            recipe = genome.load(name)["recipe"]
            faults = {key: (lambda rows, k=key: adversary.mutate(rows, k, suite[k][0]))
                      for key in suite}
            for fault, change in {**faults, **variants}.items():
                with self.subTest(name=name, fault=fault):
                    def mutant(rows):
                        return original(recipe, change(rows))

                    self.assertTrue(adversary.survives(mutant, lambda r: genome.reference(name, r),
                                                       info["laws"]))
                    with patch.object(genome, "run", lambda recipe, rows: mutant(rows)):
                        with self.assertRaisesRegex(ValueError, "failed adversary"):
                            genome.load(name)

    def test_fresh_traces(self):
        rng = random.Random(98471)
        cases = [[(i, i+rng.randint(-32, 32)) for i in range(n)] for n in (24, 32, 39)]
        for name, report in genome.replay(report="adversaries").items():
            for fault, (level, probe, strength) in report["challenges"].items():
                for base in cases:
                    rows = adversary.challenge(base, probe, strength)
                    wrong = adversary.mutate(rows, fault, level)
                    self.assertFalse(adversary.close(genome.reference(name, rows),
                                                     genome.reference(name, wrong)))

    def test_growth_and_rejection(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(genome, "SHELF", Path(folder)):
            ask = Mock(side_effect=["raw signed mean identity", "swap negate", "clip echo"])
            measure([[0, 3]], method="bias", grow=True, ask=ask)
            path = Path(folder, "adversaries/bias.json")
            data = json.loads(path.read_text(encoding="utf8"))
            self.assertEqual(data["challenges"]["clip"][1], "shift")
            genome.load("bias", ask)
            self.assertEqual(ask.call_count, 3)
            for key, bad in (("challenges", {}), ("proposal", ["unknown", "echo"]),
                             ("name", "spread"), ("version", "stale")):
                path.write_text(json.dumps({**data, key: bad}), encoding="utf8")
                with self.assertRaises(ValueError):
                    genome.load("bias", ask)
            path.unlink()
            with self.assertRaisesRegex(ValueError, "Missing adversary"):
                genome.load("bias")
            with self.assertRaisesRegex(ValueError, "Invalid hive"):
                genome.load("bias", Mock(return_value="bogus"))
            with patch.object(adversary, "mutate", side_effect=lambda rows, *args: rows):
                with self.assertRaisesRegex(ValueError, "No complete"):
                    genome.load("bias", Mock(return_value="trim loop"))
            self.assertFalse(path.exists())
            report = genome.load("bias", Mock(return_value="unique loop"), report="adversaries")
            self.assertEqual(report["challenges"]["unique"][1], "echo")
