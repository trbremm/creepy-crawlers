"""Interventions and checkpoint checks for actuator sensing."""
import json
import unittest
from mendel import proprioception
from .proprioception import ROOT, run


class Proprioception(unittest.TestCase):
    def test_scope(self):
        card=proprioception.write()
        card['gain']=1
        with self.assertRaises(ValueError):
            proprioception.grow(card)

    def test_learning_restart(self):
        a=run(431,train=True,ticks=247,save=True)
        b=run(431,train=True,ticks=266,start=a['end'],save=True)
        c=run(431,train=True,ticks=513,save=True)
        self.assertEqual(c['frames'],a['frames']+b['frames'])
        self.assertEqual(c['end'],b['end'])
        self.assertNotEqual(c['end']['organs']['local']['effort']['w'][-1],0)

    def test_pending_signal_restart(self):
        start=run(433,train=True,ticks=600,save=True)['end']
        def trial(state,n):
            return run(433,start=state,ticks=n,delivery=0,extra=1,save=True)
        c=trial(start,500)
        split=c['moves'][0][0]+1
        a=trial(start,split)
        b=trial(a['end'],500-split)
        self.assertEqual(a['frames']+b['frames'],c['frames'])
        self.assertEqual(b['end'],c['end'])
        for mode,events in c['events'].items():
            for kind,expected in events.items():
                self.assertEqual(a['events'][mode][kind]+
                                 [[t+split,k] for t,k in b['events'][mode][kind]],expected)

    def test_preceding_motion(self):
        prior=json.loads((ROOT/'fusion/reafference/held.json').read_bytes())
        rows=json.loads((ROOT/'fusion/proprioception/held.json').read_bytes())
        for old,new in zip(prior,rows[:3],strict=True):
            self.assertEqual(old['trainingMoves'],new['trainingMoves'])
            self.assertEqual(old['weights'],new['weights']['intent'])
            for before,after in [('self','self'),('substitution','replacement'),
                                 ('blocked','blocked'),('same','added'),('yoked','passive')]:
                a,b=old['groups'][before],new['groups'][after]
                self.assertEqual(a['moves'],b['moves'])
                self.assertEqual(a['events']['full'],b['events']['local']['intent'])

    def test_hidden_and_negative_controls(self):
        rows=json.loads((ROOT/'fusion/proprioception/held.json').read_bytes())
        self.assertEqual([r['seed'] for r in rows],[307,311,313,401,409,419])
        for r in rows:
            groups=r['groups']
            for name in ('self','replacement','hidden','mixed','blocked','weakMotor',
                         'added','passive','opposite','half','partial'):
                self.assertTrue(groups[name]['scores']['local']['replacement']['exact'])
            hidden=groups['hidden']
            self.assertEqual(hidden['delta'],0)
            self.assertEqual(hidden['moves'],groups['self']['moves'])
            self.assertEqual(hidden['events']['local']['intent'],[])
            self.assertEqual(hidden['scores']['local']['replacement']['hits'],16)
            self.assertEqual(hidden['scores']['noise']['replacement']['hits'],16)
            self.assertEqual(hidden['scores']['noise']['replacement']['extras'],0)
            self.assertEqual(hidden['scores']['downstream']['replacement']['misses'],16)
            self.assertEqual(groups['small']['scores']['local']['replacement']['misses'],32)
            for mode in ('delayed','dropout'):
                self.assertEqual(groups['self']['scores'][mode]['replacement']['extras'],32)
