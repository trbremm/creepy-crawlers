from collections import Counter
import unittest

import numpy as np
import torch

from mendel import chorus
from pandora.chord_receiver import cases, fit
from pandora.chord_transport import Valve
from volumes.chord_receiver import Receiver


class ReceiverTests(unittest.TestCase):
    def setUp(self):
        self.addCleanup(torch.set_num_threads, torch.get_num_threads())
        torch.set_num_threads(1)
        self.board = chorus.grow(chorus.write(points=48, seed=171, arms=["fixed"]))

    def test_no_pattern_overlap_or_pair_leak(self):
        seen = set()
        for test in (False, True):
            index, y = cases(test)
            patterns = set(map(tuple, (index%16).tolist()))
            self.assertEqual(len(patterns), 256)
            self.assertTrue(seen.isdisjoint(patterns))
            seen.update(patterns)
            for i in range(3):
                x = index[:, [j for j in range(3) if j != i]]
                self.assertEqual(Counter(map(tuple, x[y > 0].tolist())),
                                 Counter(map(tuple, x[y < 0].tolist())))

    def test_delay_and_sparse_equation(self):
        b = self.board
        r = Receiver(b, 2)
        inputs = torch.eye(3)[:2]
        x = np.zeros((2, 48))
        for t in range(5):
            r.step(inputs)
            drive = 0 if t < 3 else inputs.numpy() @ r.ports.numpy()
            x = np.tanh(.85*(b["w"]*x[:, b["idx"]]).sum(2)+b["bias"]+drive)
            np.testing.assert_allclose(r.x.numpy(), x, atol=1e-6)

    def test_frozen_synapses_reproduce_school_filter(self):
        r = Receiver(self.board, 2)
        x = torch.eye(3)[:2]
        states = []
        for _ in range(40):
            r.step(x)
            states.append(r.x)
        w = fit(states, torch.Tensor([1, -1]))
        frozen = Receiver(self.board, 2, weights=w)
        for _ in states:
            frozen.step(x)
        self.assertGreater(float(frozen.output[0]), .8)
        self.assertLess(float(frozen.output[1]), -.8)

    def test_valve_is_not_an_instant_copy(self):
        v = Valve(4171)
        values = torch.ones(64)
        first = v.step(values)
        self.assertEqual(first[0], first[-1])
        for _ in range(8):
            last = v.step(values)
        self.assertNotEqual(last[0], last[-1])
