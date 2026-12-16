import json
import unittest
import numpy as np
from .sleep_compare import OUT, restore, quiet
from mendel import sleep_cycle


class Quiet(unittest.TestCase):
    def setUp(self):
        self.card = json.loads((OUT/"results.json").read_bytes())["genome"]
        self.board = sleep_cycle.grow(self.card)
        self.path = OUT/"checkpoints/906_0_240.npz"

    def test_closed(self):
        with self.assertRaises(ValueError):
            sleep_cycle.grow(dict(self.card,booth=1))

    def test_compact(self):
        r,_ = restore(self.board,self.path)
        base = r.memory.copy()
        q = quiet(r,"full",True)
        self.assertEqual(q.memory.shape,(2,768,48))
        self.assertEqual(4*q.memory.nbytes,3*base.nbytes)
        self.assertFalse(hasattr(q,"patterns"))
        self.assertFalse(hasattr(q,"targets"))
        q.sense((.04,.01))
        q.ask((.12,0.),np.array([.9,.2]))
        prior = q.memory.copy()
        q.advance((np.array([.9,.2]),np.array([.5,.1])))
        self.assertFalse(np.array_equal(q.memory,prior*.999))
        self.assertEqual(q.memory.shape,prior.shape)

    def test_rest(self):
        r,_ = restore(self.board,self.path)
        expected = r.memory*.999**48
        np.testing.assert_allclose(quiet(r,"rest",False).memory,expected,rtol=1e-13)
