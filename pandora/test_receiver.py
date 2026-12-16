import json
import unittest
import numpy as np
from .receiver_cases import ROOT, recipe, develop
from .tuning import Tissue, present, SITE, info
from volumes.receiver import Receiver


class ReceiverTest(unittest.TestCase):
    def setUp(self):
        dna = recipe(1)
        source,board = develop(dna)
        self.t = Tissue(source)
        self.m = Receiver(board,dna)
        self.cp = json.loads((ROOT/"volumes/results/receiver_01/reader-1.json").read_bytes())["learned"]

    def test_pair(self):
        t = self.t
        present(t,[.3,0])
        t.relax(.12)
        t.pulse(SITE)
        t.relax(3)
        present(t,[0,-.3])
        t.relax(.3)
        before = t.snapshot()
        z = self.m.sense(t,.32,self.cp)
        self.assertGreater(z,0)
        self.assertLess(self.m.sense(t,-.32,self.cp),0)
        self.assertEqual(z,self.m.sense(t,.32,self.cp,mirrors=2))
        t.reset()
        t.resume(json.loads(json.dumps(before)))
        self.assertEqual(z,self.m.sense(t,.32,self.cp))

    def test_signal_and_aftereffect(self):
        zero = np.zeros((1,16,3))
        quiet,rest = self.m.bend(zero,[0])
        self.assertFalse(quiet.any() or rest.any())
        for sign in (-1,1):
            motion,rests = self.m.bend(zero,[sign*.32],plastic=1)
            self.assertTrue(motion.any() and rests.any())
            after,_ = self.m.bend(zero,[0],rest=rests)
            self.assertTrue(after.any())
            elastic,r = self.m.bend(zero,[sign*.32])
            self.assertTrue(elastic.any())
            self.assertFalse(r.any())

    def test_information(self):
        self.assertEqual(info([-1,1],[-20,20]),1)
        self.assertEqual(info([-1,1],[20,20]),0)
