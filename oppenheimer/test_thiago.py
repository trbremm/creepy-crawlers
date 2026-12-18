import json
import subprocess
import sys
import unittest

from .thiago import ACTIONS, CounterModel, evaluate, rehearsal, trial


class TestKit(unittest.TestCase):
    def test_controls(self):
        for row in evaluate(CounterModel):
            self.assertTrue(row["menu_invariant"])
            self.assertEqual(row["intact"], dict(correct=20, answered=20, total=24,
                                                  abstained_on_new=True))
            self.assertEqual(row["intact"], row["relabeled"])
            self.assertEqual(row["cut"]["answered"], 0)
            self.assertEqual(row["rotated"]["correct"], 0)
            self.assertLess(row["pooled"]["correct"], row["intact"]["correct"])

    def test_ties_and_options(self):
        m = CounterModel()
        for choice in ACTIONS[:2]:
            m.observe("one", choice)
        self.assertIsNone(m.predict("one", ACTIONS))
        self.assertIsNone(m.predict("two", ACTIONS))
        self.assertEqual(m.predict("one", ACTIONS[1:]), ACTIONS[1])

    def test_bad_output(self):
        class Outside(CounterModel):
            def predict(self, context, options):
                return "dispatch"
        with self.assertRaises(ValueError):
            trial(Outside, 73)

    def test_changed_preferences(self):
        from .thiago import Recent, reversal
        counter, recent = reversal(CounterModel), reversal(Recent)
        self.assertEqual(counter[0], recent[0])
        self.assertLess(counter[1]["correct"], recent[1]["correct"])
        self.assertEqual(recent[1]["answered"], 48)

    def test_restart(self):
        output = subprocess.check_output([sys.executable, "-B", "-S", "-m",
                                          "oppenheimer", "thiago"])
        self.assertEqual(json.loads(output), rehearsal())
