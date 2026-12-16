import copy
import json
import unittest
import numpy as np
from .dream_pruning import DIR, PATH, restore, DreamSleeper, dream_pruning, quiet, frozen, circle
from volumes.dream_pruning import unit, additions


class Dreams(unittest.TestCase):
    def setUp(self):
        self.card = dream_pruning.write(json.loads((DIR/"results.json").read_bytes())["genome"])
        board = dream_pruning.grow(self.card)
        self.r,self.c = restore(board,PATH/"checkpoints/1453_1_288.npz",DreamSleeper)

    def test_closed(self):
        with self.assertRaises(ValueError):
            dream_pruning.grow(dict(self.card,test_pressure=.06))

    def test_interference(self):
        q = unit(self.r.memory[0].T)
        def rank(arm):
            return np.linalg.matrix_rank(np.vstack((q,additions(q,self.r.theta,arm))),tol=1e-10)
        self.assertEqual(rank("linear"),np.linalg.matrix_rank(q,tol=1e-10))
        self.assertGreater(rank("dream"),rank("linear"))
        np.testing.assert_array_equal(np.roll(additions(q,self.r.theta,"dream"),1,axis=1),
                                      additions(q,self.r.theta,"rotate"))

    def test_same_rehearsal(self):
        base = copy.deepcopy(self.r)
        base.begin("questions")
        self.r.begin("dream")
        np.testing.assert_array_equal(base.targets,self.r.targets)
        self.assertFalse(np.array_equal(base.rows,self.r.rows))

    def test_ordinary_reader(self):
        r = quiet(self.r,"dream",True)
        state = r.gate.rng.bit_generator.state
        ring,_,_ = frozen(r,self.c,state)
        np.testing.assert_array_equal(ring,circle(r,self.c,state))
        self.assertEqual(r.memory.shape,(2,768,48))
        base = r.memory.copy()
        r.advance((np.array([.9,.2]),np.array([.5,.1])))
        self.assertFalse(np.array_equal(base*.999,r.memory))
