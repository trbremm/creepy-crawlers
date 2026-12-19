"""Synthetic pressure checks. Never open a device."""
import unittest
from .embryogenesis_ii import MODULE,write,grow,worker,life


class Braid(unittest.TestCase):
    def test_return_is_delayed(self):
        boards=[grow(write(True,True),n) for n in (71,83)]
        state=[None,None]
        with worker(boards,MODULE) as run:
            rows,_=life(run,103,64,states=state)
        with worker(boards,MODULE) as replay:
            tape=[s for s,c,h in rows[0][-20:]]
            target=[c for s,c,h in rows[0][-20:]]
            for cut in ('upOnly','scramble','fundamental','flatMetric','equal',None):
                replay(id=0,reset=True,state=state[0],cut={cut:True} if cut else {})
                branch=replay(id=0,tape=tape)
                self.assertEqual(branch[0]['xy'],target[0]['xy'])
                if cut:
                    self.assertNotEqual(branch[-1]['xy'],target[-1]['xy'])
                else:
                    self.assertEqual(branch,target)

    def test_genome(self):
        for regulated in (False,True):
            g=write(regulated)
            self.assertEqual(len(grow(g,23)['ports']),32)
            g['material']['hemispheres']=2
            with self.assertRaises(ValueError):
                grow(g,23)

    def test_restart_and_plasticity(self):
        boards=[grow(write(True),n) for n in (33,43)]
        state=[None,None]
        with worker(boards,MODULE) as run:
            rows,_=life(run,33,88,states=state)
            end=run(id=0,save=True)
        with worker(boards,MODULE) as run:
            tape=[s for s,c,h in rows[0]]
            run(id=0,reset=True,state=state[0])
            self.assertEqual(run(id=0,tape=tape[-20:]),[c for s,c,h in rows[0][-20:]])
            self.assertEqual(run(id=0,save=True),end)
            def trial(cut):
                run(id=0,reset=True,cut=cut)
                output=run(id=0,tape=tape)
                return output,run(id=0,save=True)
            regular,full=trial({})
            self.assertEqual(end,full)
            self.assertTrue(any(e['a']//3!=e['b']//3 and e['a']%3!=e['b']%3
                                for e in full['bonds']))
            for k in range(3):
                edges=[e for e in full['bonds'] if e['a']%3==k]
                self.assertTrue(any(e['rest']!=0 for e in edges))
                self.assertTrue(any(e['gain']!=.5 for e in edges))
            for cut in ('elastic','noPhase','frozen','aligned'):
                out,s=trial({cut:True})
                self.assertNotEqual(out[-1]['xy'],regular[-1]['xy'])
                if cut in ('elastic','frozen'):
                    self.assertTrue(all(b['rest']==0 for b in s['bonds']))
                if cut=='frozen':
                    self.assertTrue(all(b['gain']==.5 for b in s['bonds']))
                if cut=='aligned':
                    self.assertTrue(all(b['a']//3==b['b']//3 or b['a']%3==b['b']%3
                                        for b in s['bonds']))
