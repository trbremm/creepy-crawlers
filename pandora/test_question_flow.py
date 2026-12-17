"""Independent controls for the offline nested receiver."""
from itertools import product
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

from library.methods import question_flow as q


class RiverQuestions(unittest.TestCase):
    def test_flip_each_index_and_value(self):
        for d in (1, 2, 3):
            names, y = q.panel(d)
            n = 2**d
            self.assertEqual(len(y), 2**len(names))
            for i in range(d):
                flip = 1 << (n+i)
                self.assertEqual(sum(v != y[x ^ flip] for x, v in enumerate(y)), len(y)//2)
                self.assertEqual(sum(y[flip:2*flip]), sum(y[:flip]))
            for x, v in enumerate(y):
                self.assertNotEqual(v, y[x ^ (1 << (x >> n))])

    def test_channel_formula_by_enumeration(self):
        _, y = q.panel(2)
        for errors in product(range(2), repeat=2):
            mask = (errors[0] + 2*errors[1]) << 4
            actual = sum(v == y[x ^ mask] for x, v in enumerate(y))/len(y)
            self.assertEqual(actual, q.last_accuracy([1-e for e in errors]))

    def test_fit_does_not_peek(self):
        bad = dict(fit=[[256, 256], [0, 256]], test=[[0, 256], [256, 0]])
        good = dict(fit=bad['test'], test=bad['test'])
        self.assertEqual(q.accuracy(bad, 0, 'test'), 0)
        self.assertEqual(q.repair((bad, good))['adaptive'], .5)
        self.assertEqual(q.repair((good, bad))['adaptive'], .5)

    def test_panel_results(self):
        result = q.bench()
        self.assertEqual(result['all']['placements'], 41)
        self.assertEqual(result['B_majority']['rows'], 21)
        self.assertLess(result['B_majority']['late'], .51)
        self.assertGreater(result['B_other']['late'], .99)
        scores = result['all']['two_levels']
        self.assertAlmostEqual(scores['adaptive'], .9543150925)
        self.assertGreater(scores['local'], scores['both'])

    @unittest.skipUnless(os.getenv('CHOMSKY_SCHOOL'), 'optional Chomsky checkout')
    def test_external_school(self):
        raw = subprocess.check_output(
            [sys.executable, '-B', '-m', 'library.methods.question_flow',
             '--school', os.environ['CHOMSKY_SCHOOL']], cwd=Path(__file__).resolve().parents[1])
        for depth, item in enumerate(json.loads(raw)['grammar'], 1):
            self.assertEqual(item['power']['1'], 2**-depth)
            self.assertEqual(item['lookahead']['reads'], depth+1)
            self.assertGreater(item['single']['reads'], depth+1)
