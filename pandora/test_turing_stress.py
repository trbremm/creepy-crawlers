import unittest
from .seam_school import session, dna


class Stress(unittest.TestCase):
    def test_strain(self):
        gene = dna.strain()
        with self.assertRaises(ValueError):
            dna.grow(dict(gene, strain=dict(gene['strain'], on=0)))
        packet = dict(reset=True, observations=[1, 3, 5], count=0)
        state = session(gene, [packet])['saved']
        old = state['field']['load']
        self.assertTrue(0 < sum(old) < 27)
        query = dict(reset=False, observations=[], count=2)
        held = session(gene, [dict(query, hold=True)], state)['saved']
        self.assertEqual(held['field']['load'], old)
        live = session(gene, [query], state)['saved']
        self.assertNotEqual(live['field']['load'], old)
        self.assertNotEqual(live['field']['x'], held['field']['x'])
        self.assertEqual(live, session(gene, [dict(packet, count=2)])['saved'])
