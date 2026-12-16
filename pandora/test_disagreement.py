import copy
import unittest
import numpy as np
from volumes.disagreement import evidence, allocation
from .disagreement import recipe, disagreement, load, frozen, circle, quiet


class Conflict(unittest.TestCase):
    def setUp(self):
        self.board = disagreement.grow(recipe())

    def test_closed(self):
        with self.assertRaises(ValueError):
            disagreement.grow(dict(recipe(),reward=1))

    def test_opposition(self):
        self.assertEqual(evidence(np.array([[100.], [1.]])),0.)
        self.assertEqual(evidence(np.array([[100.], [-1.]])),1.)
        self.assertEqual(evidence(np.array([[2.,-3.],[1.,-4.]])),0.)
        self.assertEqual(allocation(np.zeros(4),48).sum(),0)

    def test_remove_opposition(self):
        r,_ = load(self.board,1551,0)
        q = r.imagine("conflict")
        self.assertEqual(q.shape,(48,1024))
        np.testing.assert_allclose(np.linalg.norm(q,axis=1),1.)
        self.assertFalse(any(np.all(r.address==a,axis=1).any() for a in r.imagined))
        original = r.memory.copy()
        # One outcome per address leaves no opposed evidence.
        r.settle(np.column_stack((r.address,np.zeros((len(r.address),2)))))
        self.assertEqual(len(r.imagine("conflict")),0)
        np.testing.assert_array_equal(original,r.memory)
        a,b = quiet(copy.deepcopy(r),"conflict",True),quiet(r,"questions",False)
        np.testing.assert_array_equal(a.memory,b.memory)

    def test_address_swap(self):
        r,c = load(self.board,1552,1)
        source = copy.deepcopy(r)
        r.imagine("conflict")
        counts = r.counts.copy()
        r.imagine("moved")
        self.assertFalse(np.array_equal(counts,r.counts))
        self.assertEqual(sum(r.counts),48)
        live = quiet(source,"conflict",True)
        state = live.gate.rng.bit_generator.state
        ring,_,_ = frozen(live,c,state)
        np.testing.assert_array_equal(ring,circle(live,c,state))
        m = live.memory.copy()
        live.advance((np.array([.9,.2]),np.array([.5,.1])))
        self.assertFalse(np.array_equal(m*.999,live.memory))
