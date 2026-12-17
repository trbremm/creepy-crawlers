"""Topology, reuse, and restart checks for the online material."""
import unittest
from io import BytesIO
import numpy as np
import torch
from .reversible_buds import Reversible, Growing, Unary, anatomy, probe
from .bud_life import snapshot
from volumes.somatic_buds import LIMIT


class Turnover(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        self.K, self.F, _, _ = anatomy()
        self.c = Unary(self.F)

    def form(self, cls=Reversible, **kwargs):
        return cls(self.c, self.K, self.F, 4050, [[4,4]]*2,
                   np.zeros((2, len(self.K))), ['both']*2, **kwargs)

    def test_live_cycle(self):
        from .reversible_buds import run
        trial = run(4050, .0004, 96, True)
        before, gap, after = trial['timeline'][7::8]
        for i in range(0,12,3):
            self.assertGreater(before['active'][i], gap['active'][i])
            self.assertGreater(after['active'][i], gap['active'][i])
            self.assertGreater(gap['active'][i+1], gap['active'][i])
        self.assertFalse(any(after['denied']))

    def test_selective_retirement(self):
        h = self.form(patience=2)
        for site in [2, 4, h.n+2]:
            h.sprout(h.rows, torch.tensor([site, site]))
        h.fast[0, h.n+4] = 1
        h.bend[0, h.n+4] = .7
        h.fast[1, h.n:] = h.active[1, h.n:]
        for _ in range(2):
            h.wave(torch.zeros(2))
        self.assertEqual(h.count.tolist(), [2,3])
        self.assertEqual(h.parents[0,:3].tolist(), [4,h.n,-1])
        self.assertEqual(h.end[0,h.n+2].tolist(), [int(h.end[0,4,0]),49])
        self.assertAlmostEqual(float(h.bend[0,h.n+2]), .7)
        self.assertEqual(int(h.end[0,h.n+3,1]), 48)
        self.assertFalse(h.bend[0,h.n+4:].any())
        for _ in range(50):
            h.wave(torch.zeros(2))
        self.assertFalse(h.count.any())

    def test_full_reuse(self):
        h = self.form(patience=1)
        for _ in range(LIMIT):
            h.sprout(h.rows, torch.tensor([2,3]))
        h.accum[:,h.n:] = 2
        h.wave(torch.zeros(2))
        self.assertFalse(h.accum.any())
        self.assertEqual(h.retired.tolist(), [LIMIT]*2)
        h.fast[:,4] = 1
        h.accum[:,4] = 1
        h.learn(torch.zeros(2))
        self.assertEqual(h.count.tolist(), [1,1])
        self.assertEqual(h.parents[:,0].tolist(), [4,4])

    def test_observer(self):
        h = self.form(patience=1)
        h.sprout(h.rows, torch.tensor([2,4]))
        old = {k:v.clone() for k,v in vars(h).items() if torch.is_tensor(v)}
        probe(h)
        for key, value in old.items():
            self.assertTrue(torch.equal(value, getattr(h,key)), key)

    def test_disable(self):
        a, b = self.form(floor=0), self.form(Growing)
        for _ in range(80):
            for h in (a,b):
                h.wave(torch.tensor([.1,0]))
                h.breathe()
                h.learn(torch.full((2,), .1))
        for key in ('x','parents','when','bend','lengths'):
            self.assertTrue(torch.equal(getattr(a,key), getattr(b,key)))

    def test_fading_signal(self):
        h = self.form()
        h.fast[:, 2] = .01
        h.slow[:, 2] = torch.tensor([.03, .015])
        h.signal[:, 2] = -.25
        h.learn(torch.ones(2))
        self.assertEqual(h.bend[0,2].item(), 0.)
        self.assertLess(h.bend[1,2].item(), 0.)

    def test_pressure_gate(self):
        h = self.form()
        h.accum[:, 2] = 2.
        h.fast[1, 2] = .1
        h.learn(torch.zeros(2))
        self.assertEqual(h.count.tolist(), [0,1])
        self.assertFalse(h.accum.any())

    def test_restart(self):
        a = self.form(patience=16)
        a.sprout(a.rows, torch.tensor([2,4]))
        for _ in range(10):
            a.wave(torch.zeros(2))
        a.pull(1.)
        stream = BytesIO()
        snapshot(a, stream, 0)
        stream.seek(0)
        b = self.form(patience=16)
        b.resume(stream)
        for t in range(100):
            for h in (a,b):
                h.wave(torch.tensor([0. if t < 10 else .1,0.]))
                h.breathe()
                h.learn(torch.full((2,), .1))
            self.assertTrue(torch.equal(a.pull(1.), b.pull(1.)))
            for key in ('x','quiet','retired','parents','bend','lengths','when'):
                self.assertTrue(torch.equal(getattr(a,key), getattr(b,key)), key)
        self.assertTrue(a.retired.all())
