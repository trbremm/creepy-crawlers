import unittest
from .swim_report import read, correlation, Counter


class FreeObserver(unittest.TestCase):
    def test_blind_maps(self):
        for run in ('first','rotate','more'):
            d=read(run)
            self.assertEqual(len(d['world']),280)
            self.assertEqual(len(d['evidence']),12 if run=='more' else 3)
            for eye in d['evidence']:
                self.assertEqual(sorted(eye['map']),list(range(256)))
                self.assertEqual(len(eye['rows']),240)
                self.assertEqual(eye['rows'][0][0],eye['rows'][0][1])
                visits=Counter(row[0][0] for row in eye['rows'][180:])
                top=min(i for i in visits if visits[i]==max(visits.values()))
                self.assertEqual(top, eye['top'])
                k,r=d['peaks'][top]
                x=eye['trace']
                self.assertEqual(len(x),400)
                self.assertAlmostEqual(r,correlation(x[:-k],x[k:]),places=7)

    def test_swim_independence(self):
        a,b,c=map(read,('first','more','rotate'))
        for key in ('final','world','peaks','opportunities'):
            self.assertEqual(a[key],b[key])
        self.assertNotEqual(a['final'],c['final'])
        for u,v in zip(a['evidence'],c['evidence']):
            self.assertEqual(u['map'],v['map'])
            for left,right in zip(u['rows'],v['rows']):
                for j in (1,2):
                    self.assertEqual(left[j][0],right[j][0])
