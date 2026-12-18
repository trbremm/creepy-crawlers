import json
from pathlib import Path
import unittest

from toddler import ask, answer, demo


def panel():
    return json.loads(Path(__file__).with_name("switches.json").read_bytes())


class BudgetTests(unittest.TestCase):
    def test_allowed_turn(self):
        p = demo()
        allowed = {"start": "3", "direction": "clockwise"}
        self.assertNotEqual(ask(p)["probe"], allowed)
        self.assertEqual(ask(dict(p, available=[]))["status"], "indistinguishable")
        p.update(available=[{"when": allowed, "cost": 2}])
        self.assertEqual(ask(dict(p, budget=1))["status"], "unaffordable")
        self.assertEqual(ask(p)["probe"], allowed)
        for reply, survivor in [("0", "start"), ("3", "direction")]:
            saved = json.loads(json.dumps(answer(p, reply)))
            self.assertEqual(saved["observations"], demo()["cases"])
            self.assertEqual(ask(saved)["remaining"], [survivor])
        self.assertEqual(ask(answer(p, "9"))["status"], "contradiction")

    def test_plan_against_greedy(self):
        for reverse in (False, True):
            p = panel()
            if reverse:
                p["cases"][1:] = reversed(p["cases"][1:])
            greedy = dict(target=p["target"], cases=[
                dict(when=r["when"], predictions=r["predictions"]) for r in p["cases"]])
            self.assertEqual(ask(greedy)["probe"], {"sensor": "difference"})
            for truth in ("00", "01", "10", "11"):
                self.assertEqual(len(ask(answer(greedy, ask(greedy)["predictions"][truth]))["remaining"]), 2)
                q = p
                for remaining in (2, 1):
                    a = ask(q)
                    self.assertEqual((a["cost"], a["worst_cost"], a["worst_remaining"]), (1, remaining, 1))
                    q = answer(q, a["predictions"][truth])
                self.assertEqual(ask(q)["remaining"], [truth])
                self.assertEqual(q["budget"], 0)

    def test_followup_depends_on_reply(self):
        p = dict(target="channel", budget=2, cases=[
            dict(when={"test": name}, predictions=dict(zip("abcd", bits)))
            for name, bits in (("route", "0011"), ("left", "0100"), ("right", "0001"))
        ])
        for value, channel in [("0", "left"), ("1", "right")]:
            followup = ask(answer(p, value))
            self.assertEqual(followup["probe"]["test"], channel)
            self.assertEqual(followup["budget"], 1)

    def test_stop_and_validate(self):
        self.assertEqual(ask(dict(panel(), budget=0))["status"], "unaffordable")
        self.assertEqual(ask(dict(panel(), budget=1))["worst_remaining"], 2)
        for value in (True, -1, 0.1, None):
            with self.assertRaises(ValueError):
                ask(dict(panel(), budget=value))
        for bad in (None, [{}], [{"when": demo()["cases"][0]["when"]}],
                    [{"when": {"start": "8", "direction": "clockwise"}}]):
            with self.assertRaises(ValueError):
                ask(dict(demo(), available=bad))
        with self.assertRaises(ValueError):
            ask(dict(panel(), available=[]))
        malformed = panel()
        malformed["cases"][0]["cost"] = 0
        with self.assertRaises(ValueError):
            ask(malformed)
