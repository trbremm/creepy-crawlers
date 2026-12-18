import json
from pathlib import Path
import unittest

from .curiosity import Planner, Payoff, investigate
from .curiosity_lab import offer
from .curiosity_stream import report
from .curiosity_transfer import transfer


class Questions(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(t=a and b, a=a, b=b) for a in (True, False) for b in (True, False)]
        self.plan = Planner(self.rows, "t", dict(a=2, b=5))

    def test_follow_up_depends_on_answer(self):
        for bit, expected in ((False, ["a", "t"]), (True, ["a", "b", "t"])):
            calls = []
            def read(k):
                calls.append(k)
                return bit
            row = offer(self.plan, read)
            self.assertEqual(calls, expected)
            self.assertEqual(row["spent"], 7 if bit else 2)
            self.assertEqual(row["answer"], bit)

    def test_stop_on_tie_and_no_support(self):
        p = Planner([dict(a=x, b=x, t=x) for x in (False, True)], "t", dict(a=35, b=35))
        self.assertEqual(investigate(p, self.fail)["log"], [])
        self.assertEqual(p.decide(dict(a=True, b=False), 1)["action"], "abstain")

    def test_invalid_inputs(self):
        for bad in (dict(t=1), dict(a=-1), dict(c=2)):
            with self.assertRaises(ValueError):
                Planner(self.rows, "t", bad)
        for bad in (dict(t=True), dict(a=1)):
            with self.assertRaises(ValueError):
                self.plan.decide(bad, 2)
        with self.assertRaises(ValueError):
            investigate(self.plan, self.fail, 4)

    def test_skip_is_no_evidence(self):
        memory = Payoff()
        memory.feedback(110)
        self.assertTrue(memory.decide(self.plan)["defer"])
        for _ in range(8):
            memory.feedback(None)
        self.assertEqual(memory.decide(self.plan)["measured"], 0)
        self.assertFalse(memory.decide(self.plan)["defer"])

    def test_other_words(self):
        for name, run in (("transfer", transfer), ("stream", report)):
            path = Path(__file__).with_name(f"curiosity-{name}.json")
            self.assertEqual(run(2), json.loads(path.read_bytes()))
