"""Question geometry, fitting boundary and two-branch controls."""
from itertools import product
import json
import unittest

from library.methods import question_plane as p


class Plane(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = json.loads(p.TRANSFER.read_bytes())

    def test_relative_phase_and_harmonics(self):
        for q, signs in p.QUESTIONS.items():
            weights = p.contrast(q)
            for phase in (0, .13, 1, p.pi/2):
                self.assertEqual(p.contrast(q, phase), weights)
            for counts in product(range(4), repeat=4):
                mask = sum(((1 << n)-1) << (i*p.c.N) for i, n in enumerate(counts))
                self.assertEqual(p.project(mask, weights), p.project(mask, signs))
        alternating = p.QUESTIONS['AC']
        for q in ('AB', 'AD'):
            self.assertAlmostEqual(sum(x*y for x, y in zip(alternating, p.contrast(q))), 0)
        self.assertEqual(p.contrast('AC'), alternating)

    def test_no_test_feedback(self):
        for row in self.rows:
            sites = list(p.readers(row))
            blank = [(i, enabled, (fit, None)) for i, enabled, (fit, _) in sites]
            for q in p.QUESTIONS:
                self.assertEqual(p.design(sites, [q]), p.design(blank, [q]))

    def test_switch(self):
        row = next(r for r in self.rows if r['seed'] == 195)
        study = p.intervention(row, 'AB')
        for action, right in [('local', 511), ('pooled', 383), ('mute', 383), ('combined', 511)]:
            self.assertEqual(study['edits'][action]['right'], right)
        self.assertEqual(study['edits']['combined']['reads'], 0)
        self.assertEqual(study['switch']['AC']['held']['right'], 255)
        self.assertEqual(study['switch']['AC']['retuned']['right'], 512)

    def test_transfer(self):
        result = p.report(self.rows)
        self.assertEqual(result['local'], result['direct'])
        self.assertEqual(result['local'], result['drift'])
        self.assertEqual(result['fixed']['reads'], 4869)
        self.assertEqual(result['whole']['reads'], 4394)
        self.assertEqual(result['whole']['right'], 35148)
        for t in result.values():
            self.assertEqual(sum(t[k] for k in ('right', 'wrong', 'missed', 'multiple')), 36864)
