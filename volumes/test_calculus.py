"""Executable laws and negative controls for the shelf calculus."""
import importlib.util
import json
from pathlib import Path
import unittest

from .calculus import Vertex, delay, fold, pure, substitutes, witness
from .engine import Compiler
from .latch_equivalence import ALPHABET
from .memory_classes import transition
from .substitution import (BITS, PAIR, SIGNS, first, fork, mirror, relay, returned,
                           seam, sweep, switches, wire)


class Calculus(unittest.TestCase):
    def test_return_and_reader(self):
        self.assertEqual(witness(mirror, fork), (-1,))
        self.assertIsNone(witness(mirror.then(first), fork.then(first)))
        self.assertIsNone(witness(returned(mirror, 0), returned(fork, 0)))
        self.assertEqual(witness(returned(mirror, 1), returned(fork, 1)), (".", "."))
        self.assertEqual(returned(mirror, 1).run("...."), (1, -1, 1, -1))
        self.assertEqual(substitutes(mirror, [(0, fork)], first)[0][2], None)

    def test_orientation(self):
        swap = pure(PAIR, PAIR, lambda p: p[::-1], "swap")
        self.assertIsNone(witness(fork.then(wire.beside(wire)), fork))
        self.assertIsNone(witness(seam.then(seam), wire))
        self.assertIsNone(witness(mirror.then(swap), fork.then(seam.beside(wire))))
        self.assertIsNone(witness(mirror.then(swap), seam.then(mirror)))
        self.assertIsNotNone(witness(mirror.then(swap), mirror))
        self.assertIsNone(witness(delay(SIGNS, 1).then(seam), seam.then(delay(SIGNS, -1))))
        self.assertEqual(witness(delay(SIGNS, 1).then(seam), seam.then(delay(SIGNS, 1))), (-1,))

    def test_reopen_compiled_memory(self):
        spec = json.loads(Path(__file__).with_name("examples").joinpath("latch.json").read_text())
        program = Compiler(spec).build(prune_dead=False)
        start, step, _ = transition(program, ("write", "reset", "extra"))
        board = Vertex(ALPHABET, ((False,), (True,)), start, step, "latch")
        packed = fold(board, "held")
        self.assertEqual((len(packed.classes), len(set(packed.classes.values()))), (245, 2))
        self.assertIsNone(witness(board, packed.vertex))
        small = packed.vertex.start
        history = ((1, False, 0), (0, False, 1), (0, True, 0), (1, False, 1))
        for x in history:
            small, _ = packed.vertex.step(small, x)
        original, state = packed.expand(history)
        self.assertEqual(packed.classes[state], small)
        for x in ALPHABET:
            t, y = original.step(state, x)
            self.assertEqual((packed.classes[t], y), packed.vertex.step(small, x))
        self.assertIsNone(witness(fold(packed.vertex, "again").vertex, board))

    def test_independent_registers_and_limits(self):
        d = delay(SIGNS, 1)
        self.assertEqual(d.beside(d).run([(-1, 1), (1, -1)]), ((1, 1), (-1, 1)))
        with self.assertRaises(ValueError):
            wire.then(delay(BITS, 0))
        with self.assertRaises(ValueError):
            fold(d, "too small", limit=1)
        with self.assertRaises(ValueError):
            witness(mirror, wire)

    def test_previous_sample(self):
        self.assertEqual([(n, len(f)) for _, n, _, f in relay()], [(26, 0), (28, 0), (26, 0)])
        errors, flips = sweep()
        self.assertEqual((len(errors), len(flips)), (3, 3))
        a, b, quiet, changed = flips[0]
        self.assertEqual((a, b), (.3125, -.3125))
        self.assertLess(quiet, -.3)
        self.assertGreater(changed, -.3)

    @unittest.skipUnless(importlib.util.find_spec("torch"), "optional frozen transformer shelf")
    def test_switch_search(self):
        for seed in (11, 29, 47):
            hits, gap, table, turn = switches(seed)
            self.assertEqual(hits, ["switch(0, 1, 2)"])
            self.assertGreater(gap, 1e-6)
            for (f, a, b), y in table.items():
                self.assertEqual(y, b if f else a)
            self.assertIsNone(witness(turn, seam))
            mixed = fork.then(wire.beside(turn))
            self.assertIsNone(witness(returned(mixed, 1), returned(mirror, 1)))


if __name__ == "__main__":
    unittest.main()
