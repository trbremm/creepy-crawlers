import unittest
from .cord_life import founder,day,worker,hemispheres
from .cord_priority import cells


class Priority(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c=founder(long=True)
        with worker(cls.c) as w:
            day(w,527,155)
            cls.dusk=w(save=True)

    def test_bad_card(self):
        g=hemispheres.priority()
        g['plasticity']['depth']=9
        with self.assertRaises(ValueError):
            hemispheres.grow(g)

    def test_sleep_restart(self):
        with worker(self.c,self.dusk) as w:
            w(dream=83)
            mid=w(save=True)
            w(dream=61)
            after=w(save=True)
        with worker(self.c,mid) as w:
            w(dream=61)
            self.assertEqual(after,w(save=True))
        with worker(self.c,self.dusk) as w:
            w(dream=144)
            self.assertEqual(after,w(save=True))
        for i in range(2):
            for h in range(2):
                for a,b in zip(cells(self.dusk,i,h),cells(after,i,h)):
                    self.assertEqual(a['credit'],b['credit'])

    def test_return(self):
        with worker(self.c,self.dusk) as w:
            w(night='dream')
            dawn=w(save=True)
            for i in range(2):
                for c in cells(dawn,i,0):
                    self.assertEqual(c['credit']['sleep']['returns'],0)
                    self.assertEqual(c['credit']['sleep']['weight'],0)
            day(w,921,185)
            dusk=w(save=True)
        for i in range(2):
            for h in range(2):
                returned=0
                for a,b in zip(cells(dawn,i,h),cells(dusk,i,h)):
                    cr=b['credit']['sleep']
                    n=int(bool(a['credit']['sleep']['pair']) and a['visits']<b['visits'])
                    self.assertEqual(cr['returns'],n)
                    returned+=n
                self.assertGreater(returned,0)
        with worker(self.c,dusk) as w:
            w(night='dream')
            live=w(save=True)
        with worker(self.c,dusk) as w:
            w(night='uniform')
            uniform=w(save=True)
        for i in range(2):
            self.assertNotEqual(cells(live,i,0),cells(uniform,i,0))
