"""Challenge the learned decoder independently of the original interpreter."""
from itertools import product
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from library.methods import genome, instructions, interpreter, primitive


class Interpreter(unittest.TestCase):
    def test_compositions(self):
        machine = interpreter.load()
        self.assertEqual(interpreter.fingerprint(primitive.teacher), interpreter.EXPECTED)
        rows = [(0.5, 0), (2, 1), (2, 1), (9, -1), (0.5, 0), (0.5, 0), (0, 7)]
        for selector, stages in product(primitive.selectors(), product(*primitive.STAGES)):
            program = interpreter.probe(selector, stages)
            for k in (1, 2, 4):
                self.assertEqual(interpreter.execute(machine, program, rows, k),
                                 primitive.teacher(program, rows, k), (selector, stages, k))

    def test_wrong_memory_passes_eight_but_fails_composition(self):
        machine = interpreter.load()
        machine["policy"][1] = "accepted"
        _, programs = instructions.develop()
        for name, program in programs.items():
            for rows, k in primitive.examples(name, True):
                self.assertEqual(interpreter.execute(machine, program, rows, k),
                                 primitive.reference(rows, name, k))
        trace = [(1, 7), (1, 7)]
        program = interpreter.probe(["keep", "seen"], ["replace", "once", "copy"])
        self.assertEqual(primitive.teacher(program, trace, 1), trace[:1])
        self.assertEqual(interpreter.execute(machine, program, trace, 1), [])
        with self.assertRaisesRegex(ValueError, "independent replay"):
            interpreter.validate(machine)

    def test_offline_cold_cache(self):
        # Force the entire instruction catalogue to be rebuilt without the teacher.
        instructions.catalogue.cache_clear()
        instructions.viable.cache_clear()
        interpreter._checked.cache_clear()
        with patch.object(primitive, "teacher", side_effect=AssertionError), patch(
                "pandora.hive.consult", side_effect=AssertionError):
            self.assertEqual(set(genome.replay()), set(genome.TARGETS))

    def test_missing_repair_and_corruption(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "trace.json")
            with patch.object(interpreter, "PATH", path):
                with self.assertRaisesRegex(ValueError, "Missing interpreter"):
                    genome.replay()
                with self.assertRaisesRegex(ValueError, "Invalid hive"):
                    interpreter.load(Mock(return_value="exec"))
                self.assertFalse(path.exists())
                ask = Mock(return_value="backward accepted any")
                genome.replay(ask)
                machine = interpreter.load(ask)
                ask.assert_called_once()
                self.assertNotEqual(machine["proposal"], machine["policy"])
                for key, bad in (("policy", ["backward", "input", "every"]),
                                 ("values", {}), ("modes", None), ("version", "stale")):
                    path.write_text(json.dumps({**machine, key: bad}), encoding="utf8")
                    with self.assertRaises(ValueError):
                        genome.replay(ask)
                ask.assert_called_once()

    def test_unqualified_teacher_cannot_write(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "trace.json")
            with patch.object(interpreter, "PATH", path), patch.object(
                    primitive, "teacher", return_value=[]):
                with self.assertRaisesRegex(ValueError, "No compatible"):
                    interpreter.load(Mock(return_value="forward input every"))
            self.assertFalse(path.exists())
