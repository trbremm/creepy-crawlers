import unittest
from .k19_window import audit, paired, read, score


class WindowTests(unittest.TestCase):
    def test_digest(self):
        rows = read('window',0)
        next(r for r in rows if r['angle']==0)['trace'] = 'mismatch'
        with self.assertRaises(AssertionError):
            audit(rows, list(paired(read('gain',0),read('challenge',0))))

    def test_effort(self):
        rows = read('window',1)
        rows[1]['effort'][103] += 1
        with self.assertRaises(AssertionError):
            audit(rows, list(paired(read('gain',1),read('challenge',1))))

    def test_contact_boundaries(self):
        a = dict(first=1,held=25,at=56,effort=[1]*104)
        b = dict(a,at=55)
        self.assertEqual(score([(1,a,b)]),
            [(0,0,0,0),(0,1,0,1),(1,1,0,0),(1,1,0,0),(57,47,55),(56,48,55)])
