"""Paired developmental controls on synthetic fixtures only."""
import unittest
import numpy as np
from .embryogenesis import MODULE,worker,life,write,grow
from .embryo_waves import beats


class Embryogenesis(unittest.TestCase):
    def test_isotropic(self):
        for seed in (34,56):
            variants=[grow(write(),seed,k) for k in ('inside','uniform','outside')]
            for board in variants:
                self.assertEqual(board['ports'],variants[0]['ports'])
                self.assertEqual(len(set(board['ports']+board['founders'])),64)
                self.assertEqual(board['omega'],variants[0]['omega'])
                for i,row in enumerate(board['neighbors']):
                    self.assertTrue(all(i in board['neighbors'][j] for j in row))
            self.assertRaises(ValueError,grow,dict(write(),center=3),seed)

    def test_pressure_restart(self):
        boards=[grow(write(True),i) for i in (38,39)]
        state=[None,None]
        with worker(boards,MODULE) as call:
            rows,_=life(call,92,64,states=state)
            end=[call(id=i,save=True) for i in range(2)]
        with worker(boards,MODULE) as call:
            for i,r in enumerate(rows):
                self.assertTrue(r[0][1]['speed']>0)
                self.assertEqual(len(end[i]['ids']),128)
                self.assertTrue(any(x for x in end[i]['links'].values()))
                tape=[s for s,c,h in r[-20:]]
                call(id=i,reset=True,state=state[i])
                self.assertEqual(call(id=i,tape=tape),[c for s,c,h in r[-20:]])
                self.assertEqual(call(id=i,save=True),end[i])
                call(id=i,reset=True,cut={'freeze':True})
                cold=call(id=i,tape=[s for s,c,h in r])
                self.assertFalse(any(call(id=i,save=True)['links'].values()))
                self.assertNotEqual(cold[-1]['xy'],r[-1][1]['xy'])

    def test_beat_detector(self):
        def probe(f):
            z=np.exp(2j*np.pi*np.arange(128)[:,None]*np.array([9,f])/64)
            return beats(z,np.array([0]),np.array([1]))
        self.assertEqual(probe(13)['hit'],1)
        self.assertEqual(probe(9)['eligible'],0)
