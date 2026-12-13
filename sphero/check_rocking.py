import json
import unittest
from pathlib import Path
import numpy as np
from sphero.characterize import analyze
from sphero.rocking import advance, investigation, evaluate, worlds


class BodyChecks(unittest.TestCase):
    def test_irregular_ring(self):
        t=np.arange(50)*.1+np.random.default_rng(29).uniform(0,.008,50)
        t-=t[0]
        pitch=8*np.exp(-1.2*t)*np.sin(2*np.pi*2*t)
        rows=[dict(event='sample',host_t=100+a,raw=dict(attitude=dict(pitch=b))) for a,b in zip(t,pitch)]
        result=analyze(rows,0)
        self.assertAlmostEqual(result['release_fit']['hz'],2,places=2)
        self.assertAlmostEqual(result['release_fit']['decay_per_s'],1.2,places=2)
        self.assertTrue(97<result['intervals_ms']['median']<103)
        self.assertIsNone(result['sdk_call_ms'])

    def test_pulse_and_stillness(self):
        rows=[dict(event='sample',host_t=i*.1,raw=dict(attitude=dict(pitch=0))) for i in range(30)]
        self.assertIsNone(analyze(rows,0)['release_fit'])
        rows.append(dict(event='command',sent=True,send_t=.32,return_t=.35,elapsed=.05,
                         applied=dict(left=10,right=10)))
        rows[5]['raw']['attitude']['pitch']=3
        r=analyze(rows)
        self.assertAlmostEqual(r['sdk_call_ms']['median'],30)
        np.testing.assert_allclose(r['first_motion_bracket_ms'],[80,180])

    def test_mirror_and_no_request(self):
        plus=advance((0.,)*6,20,2,.45)
        minus=advance((0.,)*6,-20,2,.45)
        np.testing.assert_allclose(plus,-np.array(minus))
        self.assertLess(plus[3],0)
        self.assertGreater(plus[0],0)
        self.assertEqual(investigation('move',.45,False),investigation('wait',.45,True))

    def test_frozen_replay(self):
        root=Path(__file__).parent/'results'
        models=json.loads((root/'balance-reflex-v1.json').read_text())
        results=json.loads((root/'balance-exam-v1.json').read_text())
        rms,_,_=evaluate(worlds(908721,240),'remote',np.array([m['weights'] for m in models]))
        np.testing.assert_allclose(rms,results['remote']['rms'],rtol=1e-10)
