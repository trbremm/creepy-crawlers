import unittest
from .duet import anatomy, shutters, route, smooth, specimen
from .duet_audit import audit
from mendel import artist_pair as mendel


class Duet(unittest.TestCase):
    def test_graph(self):
        xy,edges,_,arcs=specimen(8)
        args=(arcs[0][0][0],arcs[-1][0][-1])
        layers=anatomy(edges,*args)
        self.assertEqual(len(shutters(layers)),7)
        self.assertEqual(anatomy(edges[::-1],*args),layers)
        with self.assertRaises(ValueError):
            anatomy(edges[1:],*args)
        self.assertIsNone(route(layers,arcs[0][0][1],[None]*7))
        self.assertEqual(len(smooth(layers,xy)),7)

    def test_genomes(self):
        g=mendel.write(11)
        g["gain"]=4
        with self.assertRaises(ValueError):
            mendel.grow(g)
        for path in ([],[2,2],[-1]):
            with self.assertRaises(ValueError):
                mendel.render(path)
        with self.assertRaises(ValueError):
            mendel.render([1],texture=float("nan"))

    def test_contradiction(self):
        # Three known changes, corresponding cumulative lane orientation.
        reply=[0,1,1,0].__getitem__
        self.assertEqual(audit([1,1,1],reply)[:2],([1,0,1],1))
        self.assertIsNone(audit([0,0,0],reply)[1])
        with self.assertRaises(ValueError):
            audit([1],lambda _:None)
