"""Paired motor-copy and restart controls."""
import json
import unittest
from mendel import reafference
from .reafference import ROOT, run


class Motion(unittest.TestCase):
    def test_scope(self):
        card=reafference.write()
        card['impulse']=0
        with self.assertRaises(ValueError):
            reafference.grow(card)

    def test_restart_during_learning(self):
        board=reafference.grow(reafference.write())
        def train(n,start=None):
            return run(board,419,start=start,ticks=n,train=True,save=True)
        a=train(217)
        b=train(300,a['end'])
        c=train(517)
        self.assertTrue(c['moves'])
        self.assertEqual(c['frames'],a['frames']+b['frames'])
        self.assertEqual(b['end'],c['end'])
        self.assertNotEqual(c['end']['ears']['full']['w'][-1],0)

    def test_controls(self):
        data=json.loads((ROOT/'fusion/reafference/held.json').read_bytes())
        self.assertEqual([x['seed'] for x in data],[307,311,313])
        for r in data:
            self.assertTrue(r['changed'] and r['changedByTap'])
            g=r['groups']
            self.assertEqual(g['self']['moves'],g['yoked']['hits'])
            for mode in ['sensory','cut','delay','rotate']:
                self.assertEqual(g['self']['scores'][mode]['extras'],32)
            for name in ['self','blocked','yoked','independent','same','weak']:
                self.assertTrue(g[name]['scores']['full']['exact'])
            self.assertEqual(g['substitution']['scores']['full']['misses'],32)
            self.assertEqual(g['yoked']['scores']['long']['extras'],32)
        self.assertEqual(sum(r['groups']['opposite']['scores']['full']['extras']
                             for r in data),12)
