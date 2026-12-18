"""Regression targets for the bounded #346 replay."""
import json
import unittest

from .genesis_meaning import HERE, initial, dna


class Meaning(unittest.TestCase):
    def test_no_answer_gene(self):
        gene = initial("changed", "confirm")["gene"]
        dna.grow(gene)
        gene["inquiry"]["answer"] = 1
        with self.assertRaises(ValueError):
            dna.grow(gene)

    def test_forks(self):
        cases = json.loads(HERE.read_bytes())
        self.assertEqual(len(cases), 2)
        for case in cases:
            self.assertEqual([sum(case["practice"][i:i+8]) for i in (0,8)], [7,7])
            for world in ("changed", "deceptive"):
                for arm in ("search", "intact", "cut", "other"):
                    row = case["rows"][world+"_"+arm]
                    revise = arm == "search" or (world == "changed" and arm != "cut")
                    self.assertEqual(row["writes"], int(revise))
                    self.assertEqual(row["M"], case["expected_new" if revise else "expected_old"])
                    self.assertEqual([e["primary"] for e in row["events"]], [0,0,0,1,1,1])
                    self.assertEqual(row["K_changed"], [])
                    self.assertTrue(row["K_key_equal"])
                    self.assertEqual(row["K_correct"], 48)
                    if arm == "intact":
                        self.assertEqual(row["restored"], row["M"])
                        if case["K_walk_before"]:
                            self.assertEqual(row["walk"], case["K_walk_before"])
