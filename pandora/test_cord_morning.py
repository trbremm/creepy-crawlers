import unittest
from .cord_morning import report,day,worker,founder
from .compass import Arena


class Transfer(unittest.TestCase):
    def test_surface_changes_inputs_after_motion(self):
        pair=[Arena('yin',5) for _ in range(2)]
        pair[1].kernel=[v*.7 for v in pair[1].kernel]
        rest=dict(speed=0.,heading=0.)
        self.assertEqual(*[a.advance(rest,.1) for a in pair])
        for _ in range(4):
            x,y=[a.advance(dict(speed=.7,heading=.3),.1,noise=False) for a in pair]
        self.assertNotEqual(x['position'],y['position'])
        self.assertAlmostEqual(x['position'][0]*.7,y['position'][0])
        self.assertNotEqual(x['velocity'],y['velocity'])

    def test_same_fork(self):
        config=founder(True)
        with worker(config) as w:
            start=w(save=True)
            a=day(w,3,45)
            end=w(save=True)
        with worker(config,start) as w:
            b=day(w,3,45,response=1.)
            self.assertEqual(a,b)
            self.assertEqual(w(save=True),end)

    def test_empty(self):
        self.assertIn('Completed paired days: 0',report([],'Running'))
