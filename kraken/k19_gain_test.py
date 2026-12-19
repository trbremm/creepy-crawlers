import unittest
from .k19_gain import read, paired, summarize


class GainTests(unittest.TestCase):
    def test_mask(self):
        rows = read('gain',1)
        rows[1]['mask'][0] ^= 1
        with self.assertRaises(AssertionError):
            list(paired(rows,read('challenge',1)))

    def test_missing(self):
        with self.assertRaises(AssertionError):
            list(paired(read('gain',2)[:-1],read('challenge',2)))

    def test_paired_loss(self):
        def row(target):
            return dict(target=target,side=1,first=1,at=50,held=25,cost=1,work80=1,work=2)
        panel = [{1:row(t),.125:dict(row(t),first=-1)} for t in (1,-1)]
        out = summarize(panel,.125)
        self.assertEqual((out['full'],out['fullLost'],out['fullGained']), (1,1,1))
