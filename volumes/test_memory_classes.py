"""Regression on the earlier latch experiment, without its queue projection."""

import json
from pathlib import Path
import unittest

from .engine import Compiler
from .latch_equivalence import ALPHABET
from .memory_classes import distinguish, explore, refine


class MemoryClasses(unittest.TestCase):
    def test_infer_latch(self):
        spec = json.loads(Path(__file__).with_name("examples").joinpath("latch.json").read_text())
        programs = {cut: Compiler(spec).build(prune_dead=cut) for cut in (False, True)}
        roots, edges, _ = explore(programs, ("write", "reset", "extra"), ALPHABET)
        classes = refine(edges)
        self.assertEqual(len(edges), 245 + 4)
        self.assertEqual(len(set(classes.values())), 2)
        self.assertEqual(classes[roots[False]], classes[roots[True]])
        self.assertIsNone(distinguish(edges, roots[False], roots[True]))
        # Explain the discovered classes afterwards, on all four pruned configurations.
        off = classes[roots[True]]
        for key in edges:
            if key[0]:
                active = any(q[0] for q in key[1])
                self.assertEqual(classes[key] != off, active)
                for (write, reset, _), (out, dest) in edges[key].items():
                    held = active and not reset
                    self.assertEqual(out, (held,))
                    self.assertEqual(classes[dest] != off, held or bool(write))
        with self.assertRaises(ValueError):
            explore(programs, ("write", "reset", "extra"), ALPHABET, limit=10)
