"""Small synthetic fixtures for the offline T1 material school."""
import unittest
import numpy as np
from mendel.material import grow, say_back, write
from volumes.material import Tissue
from volumes.portable import FieldRunner
from .strain_lab import expose, readout, seams, trial, SITE


class MaterialTests(unittest.TestCase):
    def setUp(self):
        self.board = grow(write())
        self.rows = [dict(dt=.1,increment=[.004,.003]) for _ in range(12)]

    def test_identity(self):
        for seed in range(1,4):
            recipe = write(seed)
            board = grow(recipe)
            self.assertEqual(recipe,say_back(board))
            tissue = Tissue(board)
            base = FieldRunner(board)
            for _ in range(10):
                out = tissue.sample([.2,.1], .1, release=False)
                self.assertEqual(out,base.step(dict(travel=[.2,.1],probe=[0,0]))["response"])
            self.assertLess(tissue.error,1e-6)

    def test_material(self):
        report = trial(self.board,self.rows,readout(Tissue(self.board)),True)
        self.assertTrue(report["passed"])
        self.assertTrue(report["resumed"])
        self.assertEqual(report["delays"]["5.0"]["retained"],0)
        self.assertEqual(report["no_transmitter"]["change"],0)
        self.assertLess(report["no_pulse"],1e-10)

    def test_relaxation_and_refinement(self):
        tissues = [expose(self.board,self.rows) for _ in range(3)]
        for tissue, step in zip(tissues,(.02,.01,.005)):
            tissue.relax(.15,step=step)
        a,b,c = (t.xyz.copy() for t in tissues)
        self.assertLess(np.linalg.norm(c-b),np.linalg.norm(b-a))
        tissue.relax(6)
        residual = np.linalg.norm(tissue.xyz-tissue.origin)
        tissue.relax(2)
        self.assertLess(np.linalg.norm(tissue.xyz-tissue.origin),residual)
        np.testing.assert_array_equal(tissue.original,tissue.rest)

    def test_mirror(self):
        report = seams(self.board,self.rows)
        self.assertGreater(report["lateral_norm"],0)
        self.assertEqual(report["joins"][0],report["joins"][2])
        self.assertNotEqual(report["joins"][0],report["joins"][1])

    def test_yield_and_bounds(self):
        for kwargs in (dict(intent=1),dict(diffusion=float("nan")),dict(contraction=True)):
            with self.assertRaises(ValueError):
                write(**kwargs)
        tissue = expose(grow(write(plasticity=0)),self.rows)
        tissue.pulse(SITE)
        np.testing.assert_array_equal(tissue.original,tissue.rest)
        np.testing.assert_array_equal(tissue.xyz[tissue.fields],tissue.origin[tissue.fields])
        with self.assertRaises(ValueError):
            tissue.relax(-.1)

    def test_quiet(self):
        quiet = [dict(dt=.1,increment=[0,0])]*12
        tissue = expose(self.board,quiet)
        self.assertEqual(tissue.pulse(SITE)["retained"],0)
        self.assertEqual(tissue.c.max(),0)
        self.assertEqual(tissue.tick,12)
