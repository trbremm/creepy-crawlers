"""Controls for the 19 December face audit."""
import copy
import json
import unittest

from .k19_audit import analyze, SOURCE
from .k19_faces import paired, trial, torch


class TestGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.records = [json.loads(row)['x'] for row in SOURCE.read_bytes().splitlines()]

    def test_reflection_and_wrong_address(self):
        r = self.records[0]
        other = trial(r['seed'],0,True)
        self.assertEqual(paired(r,other),r)
        other['rows'][0]['order'][0] = -1
        with self.assertRaises(AssertionError):
            paired(r,other)

    def test_original_joint_counts(self):
        report = analyze(self.records)
        self.assertEqual([len(x['pass_seeds']) for a in report['arms']
                          for x in a['lags']], [5,3,9,9])
        self.assertFalse(report['passed'])

    def test_equal_or_missing_cuts_do_not_pass(self):
        rows = copy.deepcopy(self.records)
        for row in rows:
            for pair in row['cuts']:
                pair['scores'] = [[1,.7,.9,.8],[1,.7,.9,.8]]
        self.assertTrue(analyze(rows)['passed'])
        tied = copy.deepcopy(rows)
        for row in tied:
            row['cuts'][1]['scores'][1][2] = .7
        self.assertFalse(analyze(tied)['passed'])
        rows[0]['cuts'][0] = None
        self.assertFalse(analyze(rows)['passed'])
