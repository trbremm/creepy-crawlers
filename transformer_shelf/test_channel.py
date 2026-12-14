"""Regression tests for the two-bit protocol. Run from the repository root."""
import unittest
import json
from pathlib import Path

import torch

from .channel import WORLD, QUESTIONS, answers, audit, bounds
from .packet import CODES, Packet
from .radial import radial
from .hive import experiment


class TestChannel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        old = torch.get_num_threads()
        cls.addClassCleanup(torch.set_num_threads, old)
        torch.set_num_threads(1)
        cls.switch = radial("branch", 11)

    def test_limit(self):
        r = bounds()
        self.assertEqual((r["partitions"], r["feasible"], r["fixed"]), (2795, 284, 61))
        self.assertEqual((r["best_hits"], r["best_count"], r["best_recoverable"],
                          r["best_safe_hits"]), (38, 216, 0, 36))
        self.assertEqual(min(map(sum, r["required"])), 24)
        self.assertIn((12, 12), r["adaptive"])
        self.assertNotIn((12, 12), r["fixed_address"])

    def test_saved_replay(self):
        saved = json.loads(Path(__file__).with_name("hive121.json").read_text())
        live = json.loads(json.dumps(experiment()))
        for label in ("ideal", "archive", "transfer"):
            for name in live[label]["codes"]:
                for key in ("H", "I_world", "I"):
                    a, b = [r[label]["codes"][name].pop(key) for r in (saved, live)]
                    torch.testing.assert_close(torch.as_tensor(a), torch.as_tensor(b))
        self.assertEqual(saved, live)

    def test_switch_and_protocol(self):
        x = torch.tensor(WORLD)
        y = torch.tensor([answers(row) for row in WORLD])
        for name, code in CODES.items():
            block = Packet(name, switch=self.switch)
            wire = block.send(x)
            self.assertEqual((2*wire[:,0]+wire[:,1]).tolist(), code)
            groups = [tuple(row for row, m in zip(WORLD, code) if m == i) for i in range(4)]
            errors, reads, safe, _ = audit(groups)
            guess = torch.stack([block.receive(wire, q) for q in QUESTIONS], 1)
            self.assertEqual(int((guess != y).sum()), sum(errors))
            if not safe:
                with self.assertRaises(ValueError):
                    block.receive(wire[:1], "BC", lambda i, j: x[i, j])
                continue
            calls = []
            def ask(i, j):
                calls.extend(j.tolist())
                return x[i, j]
            actual = torch.stack([block.receive(wire, q, ask) for q in QUESTIONS], 1)
            self.assertTrue(torch.equal(actual, y))
            self.assertEqual(len(calls), sum(reads))

    def test_complement_and_anchor(self):
        block = Packet("relations", switch=self.switch)
        x = torch.tensor(WORLD)
        message = block.send(x)
        self.assertTrue(torch.equal(message, block.send(1-x)))
        for j, q in enumerate(QUESTIONS[:3]):
            def wrong(i, lane):
                self.assertEqual(lane.tolist(), [0]*8)
                return 1-x[i, lane]
            self.assertTrue(torch.equal(block.receive(message, q, wrong), 1-x[:, j]))
