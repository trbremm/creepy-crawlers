"""Independent table checks and replay of the hidden-bearing collision."""
import unittest

import numpy as np

from . import criticality as c
from .breadth import bit


def possible(q, f):
    table = {}
    for x in c.WORLDS:
        for code in q[x]:
            key = (x//4, *code)
            value = tuple(bit(f,x^e) for e in c.EDITS["once"])
            if table.setdefault(key,value) != value:
                return False
    return True


class CriticalityTest(unittest.TestCase):
    def test_table(self):
        for seed in range(3):
            w, _, fresh, _ = c.inputs(seed)
            q = c.quantize(c.responses(w[None],np.eye(6)[[0,2,4]][None],fresh))
            self.assertEqual(c.up(c.ALL ^ int(c.conflicts(q)[0]),c.NEEDS),
                             tuple(f for f in c.CUTS if possible(q[0],f)))

    def test_policy_questions(self):
        # A question about action at 010 followed by one at 101.
        def answers(*xs):
            return {tuple(bit(f,x) for x in xs) for f in c.FAMILY.values()}
        self.assertEqual(len(answers(4,6)),1)
        self.assertEqual(len(answers(2,5)),4)

    def test_collision(self):
        data = c.trial(2,True)["cut"]
        z, = c.winners(np.array(data["scores"]["zeta"]))
        self.assertEqual(data["labels"][z],[4,5])
        q = np.array(data["fresh"][z])
        self.assertFalse(possible(q,c.FAMILY["remember"]))
        for x in (4,6):
            self.assertIn((-1,0,0),set(map(tuple,q[x])))
        for j in c.winners(np.array(data["scores"]["info"])):
            self.assertEqual(data["outcomes"][j][1][:2],[4,127])

    def test_pole_and_routes(self):
        self.assertTrue(np.isfinite(c.loop_score(np.eye(6))))
        v = c.trial(0,True)["route"]["scores"]
        for k in ("zeta","offset","edge"):
            self.assertEqual(len(c.winners(np.array(v[k]))),6)
