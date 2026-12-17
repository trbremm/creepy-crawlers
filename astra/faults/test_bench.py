import unittest
from .bench import generate, lane, probe, run
from .score import assess, audit, possible
from .control import bisect


class FaultStudy(unittest.TestCase):
    def test_control_and_mask(self):
        for c in generate().values():
            self.assertEqual(len(possible(c, [])), 10)
            old = c["previous"]
            mask = assess(c, [], [old, lane(c, old)], "stale")
            self.assertTrue(mask["masked"])
            self.assertFalse(mask["correct"])
            for i in range(1,11):
                other = dict(c, fault=i)
                self.assertEqual(run(other, i)[-1],run(c,c["fault"])[-1])
                for first in (5,6):
                    probes = [probe(other,s) for s in bisect(other,first)]
                    self.assertLessEqual(len(probes),3)
                    self.assertEqual(possible(other,probes), [[i,lane(c,i)]])

    def test_saved_records(self):
        totals, rows = audit()
        self.assertEqual(len(rows),36)
        for group, n in zip(("none","aligned","stale"),(32,22,34)):
            self.assertEqual(totals[group]["visible"],12)
            self.assertEqual(totals[group]["correct"],12)
            self.assertEqual(totals[group]["inspections"],n)
        self.assertEqual(totals["stale"]["overturned"],12)
