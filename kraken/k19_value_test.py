import unittest
from fractions import Fraction
from kraken.k19_value import pairs, read, report, outcomes


class MaskTests(unittest.TestCase):
    def test_equal_trial_weight(self):
        def row(j, n, p):
            return dict(j=j, body=0, shift=.4, n=n, cost=1 if n==4 else 2,
                        live=dict.fromkeys(('direction','full','early'), True),
                        mean=dict.fromkeys(('direction','full','early'), p))
        r = report([row(j,4,Fraction(1,4)) for j in (0,1)] +
                   [row(j,6,Fraction(1,2)) for j in (2,3)])
        self.assertEqual(r['direction'], [4,'3/2','5/2'])
        self.assertEqual(r['full_pairs'], [2,0,0])

    def test_duplicate_subset(self):
        rows = read('value',0)
        old = read('offset',0)
        self.assertEqual(len(list(pairs(rows,old))), 96)
        a,b = [r for r in rows[:4] if r['arm']=='alternative'][:2]
        a['mask'] = b['mask']
        with self.assertRaises(AssertionError):
            list(pairs(rows,old))

    def test_silent_hit(self):
        r = outcomes(dict(target=1, side=-1, first=1, held=25, at=56,
                          mask=[1,1,0,0], wind=0, v=0))
        self.assertTrue(r['zero'] and r['full'] and r['informative'])
        self.assertFalse(r['early'] or r['direction'])

    def test_return_and_restart(self):
        for i in range(3):
            physical = {}
            for r in read('value',i):
                k = r['j']//2
                wind = k%4
                raw = [1 if k & (1<<(j%3)) else -1 for j in range(4)]
                raw[wind] = r['target']
                pressure = sum(m*v for m,v in zip(r['mask'],raw,strict=True))
                self.assertEqual(r['wind'],wind)
                self.assertEqual(r['v']==0, pressure==0)
                self.assertEqual(r['side']==1, pressure>0)
                key = (r['angle'],pressure)
                outcome = (r['first'],r['at'],r['held'])
                self.assertEqual(physical.setdefault(key,outcome),outcome)
