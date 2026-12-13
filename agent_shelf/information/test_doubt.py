import unittest
from collections import Counter
import doubt as d


class TestDoubt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank, cls.scores, _ = d.t.load(d.ROOT, "fresh", d.GROUPS)

    def test_pairs(self):
        self.assertEqual(len(set(self.bank) | set(self.scores)), 672)
        counts = Counter()
        for g, name, bit, u, v, warn in d.pairs(d.GROUPS, self.scores):
            i = g.index(name)
            for k, margin in ((-1,u), (1,v)):
                order = (g[(i+k)%3], name, g[(i-k)%3])
                lo, hi = [self.scores[d.o.scene(order, (1,bit,c))] for c in (0,1)]
                self.assertAlmostEqual(margin, hi-lo-d.t.TREE[1])
            counts[(u>=0)!=bit, (v>=0)!=bit] += 1
            self.assertEqual(warn, (u>=0)!=(v>=0))
        self.assertEqual(counts, {(False,False):72,(True,True):11,(True,False):8,(False,True):5})

    def test_margin_tie(self):
        self.assertEqual(d.matched([1,1,0,3],2),[.5,.5,1,0])

    def test_shared_aim_failure(self):
        p = d.o.scene(("hilltop","hill","top"),(0,1,0),1)
        j,(u,v,flag) = d.inspect(p,self.bank,self.scores.__getitem__)
        self.assertEqual((j,u>=0,v>=0,flag),(0,False,False,False))

    def test_original_example(self):
        b,s,_ = d.t.load(d.t.ROOT,"fresh")
        p = d.o.scene(("leaf","leaf_tip","root_tip"),(1,0,1),0)
        j,(u,v,flag) = d.inspect(p,b,s.__getitem__)
        self.assertEqual((j,u>=0,v>=0,flag),(0,False,True,True))


if __name__ == "__main__":
    unittest.main()
