"""Independent register semantics and intervention checks for the stop wire."""
import json
from pathlib import Path
import unittest

from volumes.calculus import Vertex, witness
from .clause import Scene
from .stop_repair import check, teacher
from .stop_wire import BIT, PAIRS, codebook, study


class StopWire(unittest.TestCase):
    def test_reference(self):
        def step(state, event):
            mode, active, supported = state
            if event in "FGMS":
                supported = int(event == "S" and active and mode in "FG")
                mode = event
            active = mode in "FM" or (mode == "G" and event != "H")
            return (mode, active, supported), supported

        v = teacher()
        reference = Vertex(v.inputs, BIT, ("-", False, 0), step, "register")
        self.assertIsNone(witness(reference, v))
        self.assertEqual(v.run("FSGHS"), (0, 1, 0, 0, 0))
        self.assertEqual(v.run("FSFHS"), (0, 1, 0, 0, 1))

    def test_repair(self):
        expected = json.loads(Path(__file__).with_name("stop_repair.json").read_text())
        self.assertEqual(check(), expected)
        self.assertIsNone(expected["shortest"]["patched"])
        self.assertEqual(len(expected["extra"]), 10)

    def test_new_question(self):
        old, _ = codebook(PAIRS[:1])
        new, _ = codebook(PAIRS[:2])
        self.assertEqual(old[None], old[0, 2])
        self.assertNotEqual(new[None], new[0, 2])
        for bits, expected in (("100", 0), ("000", 1)):
            scene = Scene()
            scene.tick("The beetle follows the moth unless it is hungry.", bits)
            self.assertEqual(scene.tick("The beetle no longer follows the moth.")["supported"],
                             expected)

    def test_recursive(self):
        for k in (1, 6):
            row = study(k)
            self.assertEqual(row["messages"], k+1)
            self.assertEqual([n for _, _, n in row["stages"]], [2*k+1, 3*k+2, 3*k+1])
            self.assertEqual(len(row["cut"]), 2)
