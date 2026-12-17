"""Small invariance checks for the angles assay."""
import unittest
import torch
from mendel import chorus
from pandora.mozart_angles import world, score
from volumes.question_angle import grow, fork


class Angles(unittest.TestCase):
    def test_schedule(self):
        a,b = [world(i) for i in (False,True)]
        ids = torch.cat((a[0],b[0]))
        self.assertEqual(len(torch.unique(ids%16,dim=0)),4096)
        for _, t in (a,b):
            self.assertEqual(score(t[:,0],t), [2048,0])
            self.assertEqual(score(-t[:,1],t), [0,2048])
            self.assertEqual(score(t[:,1]*0,t), [0,0])

    def test_order_and_offset(self):
        x = torch.randn(256,6,generator=torch.Generator().manual_seed(7),dtype=torch.double)
        c,w = grow(x)
        d,v = grow(x.flip(0)+3)
        self.assertTrue(torch.allclose(c+3,d))
        self.assertTrue(torch.allclose(w.abs(),v.abs()))

    def test_symmetric_contacts(self):
        board = chorus.grow(chorus.write(points=192, seed=251, arms=["fixed"], fixed_gains=(.85,)))
        for arm in fork(board,251,torch.tensor([0.,1.,-1.])):
            for value in arm.values():
                self.assertEqual(float(value[0]),0.)
                self.assertEqual(float(value[1]),-float(value[2]))
