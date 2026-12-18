"""Check the frozen comparison, including the failures."""
import json
import unittest

from . import selfhood as lab


class MatchedMotion(unittest.TestCase):
    def test_bad_card(self):
        with self.assertRaises(ValueError):
            lab.worker(dict(lab.inquiry.write(), classifier='oracle'), 907, 1)

    def test_clock_and_site(self):
        r = lab.score([[0, 0, 1], [1, 2, 1], [3, 0, 1]],
                      [[1, 1], [2, 2], [3, 0]], 4)
        self.assertEqual((r['hits'], r['missed'], r['extra'], r['false_ticks'],
                          r['right_censored']), (1, 1, 2, 1, 1))

    def test_every_founder(self):
        folder = lab.ROOT/'fusion/selfhood'
        grades = json.loads((folder/'scores.json').read_bytes())
        for seed in lab.SEEDS:
            run = json.loads((folder/f'{seed}.json').read_bytes())
            self.assertEqual(run['attempts'], 0)
            report = run['report']
            self.assertEqual(lab.grade(report), grades[str(seed)])
            self.assertTrue(run['birth_moves'])
            self.assertNotEqual(*report['weights'])
            for age in ['baseline', 'adapted', 'locked', 'returning']:
                arms = report[age]
                for key in ['sensory', 'far']:
                    for other in ['passive', 'delay', 'replace']:
                        self.assertEqual(arms['active'][key], arms[other][key])
                    self.assertEqual(arms['blocked'][key], arms['rest'][key])
                pulses = [[t+1,k] for t,k,_ in arms['active']['moves']]
                self.assertTrue(pulses)
                self.assertEqual(arms['passive']['events'], pulses)
                self.assertEqual(arms['active']['events'],
                                 pulses if age in ['adapted','locked'] else [])
            self.assertEqual(report['adapted']['active']['moves'], report['locked']['active']['moves'])
            self.assertEqual(report['baseline']['delay']['events'],report['baseline']['passive']['events'])
            self.assertFalse(report['returning']['extra']['events'])
            self.assertFalse(report['curiosity']['all']['reports'])
            for mode in ['intercept', 'yoked']:
                self.assertFalse(grades[str(seed)]['curiosity'][mode]['missed'])
