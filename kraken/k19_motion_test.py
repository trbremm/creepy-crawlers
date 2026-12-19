import json
import unittest
from math import tau
from kraken.k19_motion import ROOT, audit, measure


class ForkTests(unittest.TestCase):
    def test_tape_exchange(self):
        data = json.loads((ROOT / 'motion0.json').read_bytes())
        self.assertEqual(len(audit(data)),12)
        data['panels'][0]['cross'].reverse()
        with self.assertRaises(AssertionError):
            audit(data)

    def test_work(self):
        data = json.loads((ROOT / 'motion1.json').read_bytes())
        data['panels'][1]['live'][0]['trace'][0][3] += 1
        with self.assertRaises(AssertionError):
            audit(data)

    def test_window(self):
        row = dict(trace=[[5,0,tau,0]]*180 + [[3,4,tau,0]]*59 + [[0,0,tau,0]],
                   score=dict(path=0,work=0,net=0))
        result = measure(row,dict(trace=[[0,0,0,0]]*240))
        self.assertEqual(result['end'],0)
        self.assertEqual(result['late'],59*5/60)
        self.assertEqual(result['angle'],0)
