"""Regression checks on the measured comparison and the sensor boundary."""
import json
import unittest
from mendel import embryo
from .embryo import ROOT, node


class Growth(unittest.TestCase):
    def test_scope(self):
        card=embryo.write()
        board=embryo.grow(card)
        self.assertTrue(set(board['sites']).isdisjoint(board['stages'][0]['inputs']))
        card['surface']['layers'][0]=0
        with self.assertRaises(ValueError):
            embryo.grow(card)

    def test_reader(self):
        # Synthetic weights make a second-layer impulse cancel a later
        # first-layer impulse. Blanking that channel must reveal the impulse.
        h=dict(depth=1, fraction=.55)
        def state(weight):
            return dict(mode='pair',w=[0,weight],history=[[0,0]]*8,peak=1)
        first=[1]+[0]*15
        second=[0]*8+first[:8]
        data=node(h=h,states=dict(pair=state(1),blind=state(0)),
                  near=[[second,first],[first],[first]])
        self.assertEqual(data['pair'],[[],[[0,0]],[[0,0]]])
        self.assertEqual(data['blind'][0],[[1,0]])

    def test_evidence(self):
        rows=json.loads((ROOT/'fusion/embryo/held.json').read_bytes())
        self.assertEqual({(r['seed'],r['pulses']) for r in rows},
                         {(s,b) for s in (211,223,227) for b in (True,False)})
        for row in rows:
            def exact(mode):
                return sum(case['exact'] for case in row['totals'][mode].values())
            self.assertEqual(exact('experienced'),113)
            self.assertEqual(exact('reset'),113)
            self.assertEqual(row['emitted']['experienced'],row['emitted']['mature'])
            self.assertEqual(exact('swap'),73)
            self.assertEqual(row['totals']['experienced']['alias']['exact'],0)
            self.assertEqual(row['totals']['blind']['internal2']['exact'],0)
            self.assertEqual(row['totals']['experienced']['adjacent']['hits'],16)
            self.assertEqual(row['totals']['both']['silent']['exact'],0)
