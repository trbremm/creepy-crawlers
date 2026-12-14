import json
import unittest
import torch

from .trust import ROOT, SEEDS, replay


class TrustReplay(unittest.TestCase):
    def test_saved_choices_and_controls(self):
        self.addCleanup(torch.set_num_threads, torch.get_num_threads())
        torch.set_num_threads(1)
        result = json.loads(json.dumps(replay()))
        self.assertEqual(result, json.loads((ROOT.parent / "trust_report.json").read_bytes()))
        methods = result["methods"]
        self.assertEqual(result["checks"], 12*6*8*3)
        self.assertEqual(result["changed"], sum(result["by_group"]))
        self.assertEqual(result["novel_changed"], 376)
        for seed in SEEDS:
            row = methods[str(seed)]
            self.assertEqual(row["anchor"] + methods[f"swap-{seed}"]["anchor"], result["changed"])
            self.assertEqual(methods[f"blank-{seed}"], methods["old"])
            self.assertEqual(row["local_bits"] - methods["old"]["bits"],
                             row["anchor"] - methods["old"]["anchor"])
            self.assertEqual(row["bits"] - methods["old"]["bits"],
                             row["repaired"] - row["spoiled"])
        self.assertEqual(result["example"]["truth"], [0,0,0])
        self.assertEqual(result["example"]["decoded"], [1,0,1])
