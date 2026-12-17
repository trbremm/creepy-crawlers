"""Check the signed quotient and deliberately lose one distinction at a time."""
from fractions import Fraction
from itertools import product
import json
import unittest

from mendel.branch_field import contrast, grow_priority
from .contrast_school import DEST, run


class Contrast(unittest.TestCase):
    def test_projection(self):
        decay, retention = Fraction(99,100), Fraction(3,4)
        for a,b,x,y in product(range(-2,3), repeat=4):
            self.assertEqual(a>b,a-b>0)
            for i,j,out in product((-1,0,1),(-1,0,1),(-1,1)):
                left = decay*x+i*out
                right = decay*y+j*out
                delta = decay*(x-y)+(i-j)*out
                self.assertEqual(left-right,delta)
                for pulse in (-1,1):
                    self.assertEqual((retention*a+pulse*left)-(retention*b+pulse*right),
                                     retention*(a-b)+pulse*delta)

    def test_missing_is_different_from_zero(self):
        p = (0,0,0)
        key = (p,0)
        decisions = []
        for touched in (True,False):
            net = grow_priority(contrast(),[p,(0,1,0),(0,0,1),(1,0,0)])
            net.weights[key] = [1.]
            if touched:
                net.tags[key] = [0.]
            net.consequence(1)
            net.tags[key] = [-.625]
            net.consequence(1)
            decisions.append(net.choose_original(key))
        self.assertEqual(decisions,[False,True])

    def test_saved_controls(self):
        rows = run()
        self.assertEqual(rows,json.loads((DEST/'contrast.json').read_bytes()))
        saved = {r['seed']:r for f in DEST.glob('priority-*.json') for r in json.loads(f.read_bytes())}
        for row in rows:
            self.assertEqual(row['errors'],0)
            self.assertLess(row['peak'],1e-12)
            for arm,score in row['scores'].items():
                self.assertEqual(score,saved[row['seed']]['arms'][arm])
