"""Regression tests for the growth decision and its cheaper alternative."""
import unittest

from .growth import LAYOUTS, build, pulses, quantized, score, separated
from .growth_recursive import compile_path, grow, observe


class GrowthTest(unittest.TestCase):
    def test_existing_board(self):
        self.assertEqual(len(build(LAYOUTS[0]).states),3)
        self.assertEqual(len(compile_path(LAYOUTS[0],[("relay",3),("relay",4)]).states),5)
        self.assertEqual(len(compile_path(LAYOUTS[0],[("store",3),("store",4)]).states),3)

    def test_hidden_sign(self):
        paths = [[("relay",3)],[("relay",3),("relay",4)]]
        a,b = [dict(quantized(observe(LAYOUTS[0],p,pulses(38,1),(5,)))) for p in paths]
        self.assertEqual(a[0],a[4])
        self.assertEqual(b[0][:-1],a[0])
        self.assertEqual(b[4][:-1],a[4])
        self.assertEqual((b[0][-1],b[4][-1]),(-1,1))

    def test_recursive_decision(self):
        layout = LAYOUTS[0]
        path,trace = grow(layout,["store","relay"])
        self.assertEqual(path,[("store",3),("store",4)])
        self.assertEqual([x["before"] for x in trace],[16,24])
        cal = observe(layout,path,pulses(34,4))
        test = observe(layout,path,pulses(38,8))
        self.assertEqual(score(cal,test),(1.,28,127))
        # The missing sign cannot be recovered from any identical input pair.
        self.assertLessEqual(separated(observe(layout,path,pulses(38,8,"erase"))).bit_count(),24)
        late = observe(layout,path,pulses(41,8),(6,))
        self.assertEqual(score(cal,late),(.125,24,7))
        self.assertEqual(score(observe(layout,path,pulses(34,4),(6,)),late),(.5,24,7))
