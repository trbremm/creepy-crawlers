"""Offline checks for independent labels, paired prompts and frozen routing."""
import unittest
from channel import PAIRS, requests, grammar
from collect import VALUES
from score_channel import *


class ChannelChecks(unittest.TestCase):
    def test_questions(self):
        old = {tuple(sorted(ab)) for split in VALUES.values() for ab in split}
        new = {tuple(sorted(ab)) for ab in PAIRS}
        self.assertFalse(old & new)
        self.assertEqual(len(new), 4)
        self.assertEqual(len(list(requests("fresh"))), 24)
        self.assertEqual(len(missed()), 7)
        for key, q, t in fresh():
            nums = list(map(int, re.findall("[0-9]+", q)))
            self.assertEqual(len(nums), 2)
            self.assertEqual(t, [sum(nums), max(nums)-min(nums), max(nums)][int(key[-1])])
            self.assertIsNone(grammar("free-"+key))
            self.assertEqual(grammar("digits-"+key), GRAMMAR)

    def test_no_arithmetic(self):
        self.assertEqual(equation("6 + 17 = 23"), 23)
        self.assertEqual(equation("6 + 17 = 61"), 61)
        self.assertEqual(equation("35-19=16\n\n16"), 16)
        self.assertEqual(equation("17"), 17)
        for text in ("35-19=16\n17", "17 + 3 =", "17 beans", "6 + 17 = 23\nThe", "2-4=-2"):
            self.assertIsNone(equation(text))

    def test_replay(self):
        path = HOME/"integer1/channel-report.json"
        if not path.exists():
            self.skipTest("Collect and score integer1 first")
        report = json.loads(path.read_text())
        for split, cases in [("fresh",list(fresh())), ("selected",missed())]:
            block = report[split]
            self.assertEqual(sum(block["digit_stops"].values()), 4*len(cases))
            for i, case in enumerate(cases):
                pair, _ = load_pair(path.parent, *case)
                for arm, row in pair.items():
                    trace = block[arm]["trace"][i]
                    self.assertEqual(row[3], trace["answers"])
                    self.assertEqual(trace["hits"]["ceiling"], int(row[2] in row[3][:3]))
                    for name, order in trace["orders"].items():
                        self.assertEqual(trace["hits"][name], int(row[3][order[0]] == row[2]))
                self.assertEqual(block["free"]["trace"][i]["orders"], block["digits"]["trace"][i]["orders"])
            for counts in block["transitions"].values():
                self.assertEqual(sum(counts.values()), len(cases))
        self.assertEqual(len(report["equation"]["trace"]), 9)
