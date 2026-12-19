import unittest
from .k19_challenge import audit, read, metrics


class ChallengeTests(unittest.TestCase):
    def test_incomplete_balance(self):
        with self.assertRaises(AssertionError):
            audit(read('challenge',0)[1:])

    def test_exchange(self):
        data = read('challenge',1)
        r = next(r for r in data if r['arm']=='zero')
        r['trace'] = 'another trajectory'
        with self.assertRaises(AssertionError):
            audit(data)

    def test_charge(self):
        data = read('challenge',2)
        r = next(r for r in data if r['arm']=='oneA')
        r['cost'] = 2
        with self.assertRaises(AssertionError):
            audit(data)

    def test_hold(self):
        r = dict(first=1,side=-1,target=1,held=25,at=55,cost=2,work=10,work80=7)
        self.assertEqual(metrics(r)['early'],1)
        r['at'] = 56
        self.assertEqual(metrics(r)['early'],0)
        self.assertEqual(metrics(r)['full'],1)
        self.assertEqual(metrics(r)['direction'],0)
