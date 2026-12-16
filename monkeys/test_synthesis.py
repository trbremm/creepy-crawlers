import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import tempfile
from pathlib import Path
import unittest

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication
from .__main__ import Studio
from .brain import Brain
from .grow import DEMOS
from pandora.synthesis import solve


PAL = '''["abc"] -> false
["AbA"] -> true
["xy"] -> false
["acca"] -> true
["P"] -> true'''
EXTRA = '''
["Abba"] -> true
["Cat"] -> false
[""] -> true
["rADar"] -> true
["abca"] -> false'''
BATCH = "[[2, 4]] -> 20\n[[]] -> 0\n[[-3, 0, 7]] -> 15\n[[5]] -> 16"


def emitted(solution):
    scope = {"__name__": "test"}
    exec(solution.code, scope)
    return next(v for v in scope.values() if callable(v))


class SynthesisTests(unittest.TestCase):
    def test_fresh_inputs(self):
        cases = [
            (*DEMOS["Numbers"], [((0,), 1), ((-11,), -32), ((18,), 55)]),
            (*DEMOS["Text"], [((" New  Delhi ",), "new-delhi"), (("ONE",), "one"), (("",), "")]),
            (*DEMOS["Lists"], [(([2, -8, 6],), 40), (([-9, -1],), 0), (([0, 7],), 49)]),
            (*DEMOS["Two inputs"], [((6, -8), 14), ((-3, 2), 5), ((0, 0), 0)]),
            ("pal(x)", PAL + EXTRA, [(("RaceCar",), True), (("Rotor",), True), (("abbc",), False)]),
        ]
        for sig, rows, checks in cases:
            with self.subTest(sig=sig):
                result = solve(sig, rows)
                f = emitted(result)
                print(sig, result.expression, result.attempts)
                for args, expected in checks:
                    self.assertEqual(f(*args), expected)
                    self.assertIs(type(f(*args)), type(expected))

    def test_ambiguity_and_target_swap(self):
        shortcut = emitted(solve("pal(x)", PAL))
        self.assertFalse(shortcut("Abba"))
        for k in (-1, 1):
            rows = "\n".join(f"[{x}] -> {x+k}" for x in (-7, 0, 4))
            self.assertEqual(emitted(solve("same(x)", rows))(50), 50+k)

    def test_growth(self):
        with tempfile.TemporaryDirectory() as home:
            path = Path(home) / "lessons.sqlite"
            b = Brain(path)
            sig, rows = DEMOS["Numbers"]
            b.remember(sig, rows, b.grow(sig, rows))
            b.db.close()
            b = Brain(path)
            try:
                with self.assertRaisesRegex(ValueError, "No fit"):
                    b.grow("invoice(xs)", BATCH, reuse=False, max_size=3)
                result = b.grow("invoice(xs)", BATCH, max_size=3)
                print("invoice", result.expression, result.attempts)
                self.assertEqual(result.used, ("price",))
                self.assertEqual(emitted(result)([10, -5, 0, 1]), 22)
                b.remember("invoice(xs)", BATCH, result)
                self.assertEqual(emitted(b.grow("again(xs)", BATCH, max_size=2))([]), 0)
            finally:
                b.db.close()

    def test_bad_input_and_budget(self):
        for rows in ("[1] -> 1\n[1] -> 2", "[1] -> 1\n[2] -> true",
                     "[1] -> print(100)\n[2] -> 2", "[1] -> 0.1\n[2] -> 0.2"):
            with self.assertRaises(ValueError):
                solve("f(x)", rows)
        with self.assertRaises(ValueError):
            solve("bad(x): pass #", DEMOS["Numbers"][1])
        with self.assertRaisesRegex(ValueError, "within 1 attempts"):
            solve(*DEMOS["Numbers"], budget=1)

    def test_dialog_to_process(self):
        app = QApplication.instance() or QApplication([])
        with tempfile.TemporaryDirectory() as home:
            w = Studio(Path(home))
            w.show()
            try:
                def start():
                    dialog = w.grow_dialog
                    dialog.search.click()
                    dialog.job.finished.connect(accept)

                def accept():
                    dialog = w.grow_dialog
                    if dialog.result:
                        dialog.inputs.setText("[12]")
                        dialog.check.click()
                        self.prediction = dialog.answer.text()
                        dialog.remember.setChecked(True)
                        dialog.use.click()
                    else:
                        dialog.reject()

                QTimer.singleShot(0, start)
                w.grow()
                self.assertEqual(self.prediction, "37")
                self.assertIn("def price(x)", w.editor.toPlainText())
                self.assertEqual(w.brain.operations()[0][0], "price")
                w.run_button.click()
                self.assertTrue(w.process.waitForFinished(6000))
                self.assertIn("Passed 4 examples", w.output.toPlainText())
            finally:
                w.editor.document().setModified(False)
                w.close()
