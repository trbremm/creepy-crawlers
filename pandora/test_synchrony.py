"""Timing acquisition, disabled timing, distinct sites and offline restart."""
import unittest
import json
from .chronos import ROOT
from mendel import synchrony
from .synchrony import listen,channel


class Synchrony(unittest.TestCase):
    def test_scope(self):
        card=synchrony.write()
        card['depth']=64
        with self.assertRaises(ValueError):
            synchrony.grow(card)

    @staticmethod
    def stream():
        samples=[]
        for t in range(600):
            x,y,c=[0]*16,[0]*8,[0]*8
            k=t//30%8
            if t%30==5:
                y[k]=.73
                c[k]=1
            if t%30==6:
                x[k]=.25
            samples.append((x,y,c))
        return channel(samples,(7,2),'normal',11)

    def test_restart(self):
        stream=self.stream()
        modes=['adaptive','off','guarded']
        whole=listen([stream],practice=True,modes=modes)[0]
        # Cut after the motor fires but before the last sensory frame.
        a=listen([stream[:307]],practice=True,modes=modes)[0]
        b=listen([stream[307:]],{m:a[m]['end'] for m in modes},True,modes)[0]
        for m in modes:
            self.assertEqual(whole[m]['end'],b[m]['end'])
            merged=a[m]['actions']+[[t+307,*rest] for t,*rest in b[m]['actions']]
            self.assertEqual(merged,whole[m]['actions'])
        self.assertEqual(whole['adaptive']['actions'][-1][2:],[7,2,True,True])
        self.assertEqual(whole['off']['actions'][-1][2:4],[0,0])

    def test_wrong_address(self):
        data=self.stream()
        swapped=[[x,y[1:]+y[:1],c] for x,y,c in data]
        a,b=listen([data,swapped],practice=True,modes=['adaptive'])
        self.assertTrue(a['adaptive']['actions'][-1][-1])
        self.assertFalse(b['adaptive']['actions'][-1][-1])
        self.assertTrue(b['adaptive']['actions'][-1][-2])

    def test_locked_results(self):
        rows=json.loads((ROOT/'fusion/synchrony/fresh.json').read_bytes())
        self.assertEqual([r['seed'] for r in rows],[601,607,613])
        for r in rows:
            self.assertEqual(r['practice'][-1][2:4],r['lags'])
            cases=r['trials']
            for name in ('shift','shiftHidden'):
                actions=cases[name]['guarded']['actions']
                self.assertEqual(actions[-1][2:],[8-v for v in r['lags']]+[True,True])
            for name in ('normal','hidden','dead','allFirst','noise'):
                self.assertTrue(cases[name]['guarded']['scores']['exact'])
            self.assertEqual(cases['allFirst']['adaptive']['events'],
                             cases['dead']['adaptive']['events'])
            self.assertEqual(cases['shiftHidden']['frozen']['scores']['hits'],0)
            for t,k,x,y,a,b in cases['dead']['guarded']['actions']:
                self.assertTrue(a)
                self.assertEqual(b,t-9>=1152)
        def total(name,key):
            return sum(r['trials'][name]['guarded']['scores'][key] for r in rows)
        self.assertEqual(total('shiftHidden','misses'),6)
        self.assertEqual(total('jitter','extras'),3)
        self.assertEqual(total('noiseDead','extras'),31)
