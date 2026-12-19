"""Paired regressions for the evaluator. No authority over the animal."""
import json
import unittest
from .arbitration_score import grid, winner, schedules, SEEDS, HERE, sensitivity


class Arbitration(unittest.TestCase):
    def test_only_second_marker_changes(self):
        for seed in SEEDS:
            mismatches=0
            for a,b in zip(grid(seed,False),grid(seed,True),strict=True):
                x,y=a.pop('markers'),b.pop('markers')
                mismatches+=a.pop('side')!=b.pop('side')
                self.assertEqual(a,b)
                self.assertEqual(x[0],y[0])
                self.assertEqual(x[1][0],y[1][0])
                self.assertEqual(abs(x[1][1]),abs(y[1][1]))
            self.assertEqual(mismatches,64)

    def test_linear_threshold_flips(self):
        def sample(d):
            values=[.5+d,.5,.1,.1]
            return [0 if winner(values) else 4,*values]
        row=[sample(d) for d in (0,-.0001,.0001,-.01,.01,-.05,.05)]
        self.assertEqual(sensitivity([row]),dict(min_margin=0, flips=[1]*3,linear_errors=[0,0]))

    def test_schedule_exposes_worse_timing(self):
        cases=[dict(fee=.05)]*2
        live=[[0,0,0],[1,0,.05]]
        opposite=[[1,0,.05],[0,0,1]]
        r=schedules(cases,dict(trials=[live,[],opposite]),(cases,opposite))
        self.assertEqual(r,dict(regular=1.05,exchange=1.05,never=1,always=.1))
        with self.assertRaises(AssertionError):
            schedules(cases,dict(trials=[live,[],live]),(cases,live))

    def test_paired_coverage(self):
        records=json.loads((HERE/'results/2026-12-18/2059-seebug-arbitration.json').read_bytes())
        expected={(s,n,b) for s in SEEDS for n in (128,512) for b in (True,False)}
        self.assertEqual(len(records),len(expected))
        self.assertEqual({(r['seed'],r['n'],r['sham']) for r in records},expected)
        for r in records:
            self.assertLessEqual(r['follow'],r['different'])
            self.assertEqual(r['scores']['live']['n'],128)
            if r['n']==512:
                self.assertEqual(r['scores']['live']['counts'],r['scores']['deaf']['counts'])
                self.assertEqual(r['scores']['live']['looks']+r['scores']['opposite']['looks'],128)

    def test_artificial_boundary_null(self):
        records=json.loads((HERE/'results/2026-12-18/2059-seebug-arbitration.json').read_bytes())
        scans=[r['boundary']['scan'] for r in records if r['boundary']]
        self.assertEqual(len(scans),9)
        for low, negative, zero, positive, high in scans:
            for sign,row in [(-1,negative),(1,positive)]:
                # The outer pair spans .02. Predict the inner +/- .0001.
                predicted=[z+sign*(h-l)/200 for z,h,l in zip(zero[1:],high[1:],low[1:])]
                self.assertEqual(winner(predicted),int(row[0]==0))
