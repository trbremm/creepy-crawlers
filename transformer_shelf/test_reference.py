import json
import unittest
from unittest.mock import patch

import torch

from .channel import WORLD
from .packet import Packet
from .reference import ROOT, SEEDS, Monitor, exercises, guarded
from .reference_replay import experiment


class ReferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(torch.set_num_threads, torch.get_num_threads())
        torch.set_num_threads(1)
        cls.block = Packet("relations")

    def test_interventions(self):
        old, lane, new = exercises()
        packet = self.block.send(old)
        self.assertTrue(torch.equal(packet, self.block.send(1-old)))
        changed = old.gather(1, lane[:, None]).flatten() != new
        for seed in SEEDS:
            for mode in ("learned", "anchor", "none"):
                m = Monitor.load(mode, seed)
                tag = m.seal(old)
                pred = m.alarm(packet, tag, lane, new)
                if mode == "none":
                    self.assertEqual(int((pred == changed).sum()), 24)
                    continue
                self.assertTrue(torch.equal(m.seal(1-old), 1-tag))
                self.assertTrue(torch.equal(pred, changed))
                self.assertTrue(torch.equal(m.alarm(packet, 1-tag, lane, new), ~changed))

    def test_equal_source_swap(self):
        old = torch.tensor(WORLD)
        m = Monitor.load("learned", 11)
        # B is substituted without telling the receiver that it wasn't A.
        lane = torch.zeros(len(old), dtype=torch.long)
        alarm = m.alarm(self.block.send(old), m.seal(old), lane, old[:, 1])
        self.assertEqual(int((old[:, 0] == old[:, 1]).sum()), 4)
        self.assertTrue(torch.equal(alarm, old[:, 0] != old[:, 1]))

    def test_reject_before_decode(self):
        old, lane, _ = exercises()
        m = Monitor.load("learned", 11)
        wrong = 1-old.gather(1, lane[:, None]).flatten()
        packet = self.block.send(old)
        with patch.object(self.block, "receive", side_effect=AssertionError):
            keep, decoded = guarded(self.block, m, packet, m.seal(old), lane, wrong)
        self.assertEqual(len(keep), 0)
        self.assertEqual(tuple(decoded.shape), (0, 3))

    def test_frozen_replay(self):
        saved = json.loads((ROOT / "report.json").read_text())
        result = experiment()
        for key, row in result["samples"].items():
            for seed in SEEDS:
                stats = row["models"][f"learned-{seed}"]
                self.assertEqual(stats["fn"] + stats["fp"], 0)
                self.assertEqual(stats["accepted_inconsistent"], 0)
                self.assertEqual(stats["rollback_inconsistent"], 0)
            self.assertEqual(row["unguarded_inconsistent"], 3 * row["changed"])
        self.assertEqual(result["tags"], saved["tags"])
        for name, row in result["samples"].items():
            self.assertEqual(row["changed"], saved["samples"][name]["changed"])
            self.assertEqual(row["majority_hits"], saved["samples"][name]["majority_hits"])
        self.assertEqual(result["samples"]["fresh"]["models"]["learned-11"]["accepted_true"], 1498)
