import hashlib
import json
import unittest

from pandora import cajal_river as lab


class RiverTest(unittest.TestCase):
    def test_pairs(self):
        panels = lab.fixtures()
        self.assertEqual(len(panels), 6)
        for block in panels:
            self.assertEqual(len(block['panel']), 64)
            for a, b in block['panel']:
                self.assertEqual([a['source'], b['source']], [5, 7])
                self.assertEqual(a['open'][0], b['open'][0])
                for t in (a, b):
                    self.assertEqual(t['equal'][0], 0)
                    self.assertEqual(t['swap'][1], -t['equal'][1])
                    self.assertEqual(t['pool'], [0, 0, 0])

    def test_bench(self):
        for pupil in json.loads((lab.LAB/'river-pupils.json').read_bytes())['pupils']:
            board = lab.cajal.grow(pupil['genome'])
            self.assertEqual(hashlib.sha256(lab.cajal.canonical(board).encode()).hexdigest(),
                             pupil['board_sha256'])
            for second in (False, True):
                rows = lab.trials(pupil['genome']['seed'], second)
                self.assertEqual(len(rows), 384)
                for i in range(6):
                    part = rows[64*i:64*i+64]
                    self.assertEqual({r['motor'] for r in part}, {(i+second)%2})
                    for group in (part[:48], part[48:]):
                        self.assertEqual(sum(r['label'] for r in group), len(group)//2)
                    self.assertEqual([r['blind'] for r in part], [False]*48+[True]*16)

    def test_saved_controls(self):
        for experiment in json.loads((lab.LAB/'river-results.json').read_bytes()).values():
            for seed in experiment['by_seed']:
                self.assertEqual(seed['adaptive'], seed['restart'])
                for key in ('calibrated_swap', 'calibrated_pool'):
                    for before, after in zip(seed['calibrated_equal']['blocks'], seed[key]['blocks']):
                        self.assertEqual(before['motor'], after['motor'])
                        self.assertEqual(before['first16'], after['first16'])
