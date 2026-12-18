import unittest

from .recovery import project, reopen, audit, repair, remember
from .recovery_lab import laboratory, port


class Recovery(unittest.TestCase):
    def test_all_three_change_functions(self):
        for bits in range(256):
            truth = [bool(bits & 1 << x) for x in range(8)]
            fit = project(dict(enumerate(truth)), 8)
            self.assertEqual(fit["forecast"], truth)
            for x in range(8):
                undo = repair(truth, x)
                valid = [y for y in range(8) if y & x == y and truth[y]]
                if not valid:
                    self.assertIsNone(undo)
                else:
                    self.assertTrue(truth[x ^ undo])
                    self.assertEqual(undo.bit_count(), min((x ^ y).bit_count() for y in valid))

    def test_projection_reopens(self):
        rows = {0: True, 1: False, 2: True}
        self.assertEqual(project(rows, 4)["key"], 1)
        remember(rows, 3, True)
        self.assertEqual(project(rows, 4)["key"], 3)
        with self.assertRaises(ValueError):
            remember(rows, 3, False)

    def test_ignored_bit_probe(self):
        old = dict(history=[dict(input=x, observed=x % 2 == 0) for x in [0, 1, 2]],
                   forecast=[True, False, True, False], rule=[1])
        truth = [True, False, True, True]
        reduced = reopen(old, truth.__getitem__, stress_ignored=False)
        self.assertFalse(reduced["model"]["forecast"][3])
        self.assertEqual(reopen(old, truth.__getitem__)["model"]["forecast"], truth)
        self.assertEqual(audit(old["forecast"], truth)["unnecessary"], 1)

    def test_bad_evidence(self):
        for rows, size in [({2: True}, 2), ({1: 1}, 4), ({}, 64), ({}, 3)]:
            with self.assertRaises(ValueError):
                project(rows, size)

    def test_actual_destination(self):
        with laboratory() as entries:
            pair = port(entries, "pair", 2)
            decoy = port(entries, "decoy", 2)
            self.assertTrue(pair(0) and decoy(0))
            self.assertFalse(pair(1) or pair(2))
            self.assertTrue(pair(3))
            self.assertFalse(decoy(3))
