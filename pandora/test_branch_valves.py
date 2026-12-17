"""Check valve orientation, the zeta control and event counts independently."""
import json
from pathlib import Path
import unittest

from mendel.branch_field import grow_relay, relay
from pandora.branch_valves import PATHS, assay, links, train


class Valves(unittest.TestCase):
    def test_valve(self):
        points = [(i, 0, 0) for i in range(4)]
        for mode in ('valve', 'open', 'flip'):
            net = grow_relay(relay(mode), points)
            a, b = points[:2]
            self.assertEqual(net.permits(a, 0, b), mode == 'open')
            net.field.develop(a, [0])
            self.assertEqual(net.permits(a, 0, b), mode != 'flip')
            net.field.develop(b, [1])
            self.assertFalse(net.permits(a, 0, b))
            self.assertFalse(net.permits(b, 1, a))
            net.field.develop(b, [1])
            self.assertEqual(net.permits(a, 0, b), mode == 'flip')

    def test_transpose_and_measurement(self):
        rows = json.loads(PATHS.read_bytes())
        saved = json.loads((Path(__file__).parents[1]/'pandora/results/valves/branch-valves.json').read_bytes())
        for i in (32, 48, 49, 50):
            row = rows[i]
            a, b = [grow_relay(relay(mode), row['ports']) for mode in ('valve', 'flip')]
            for net in (a, b):
                train(row, net.field)
            self.assertEqual(links(b), {(y, x) for x, y in links(a)})
            result = assay(row)
            self.assertEqual(result['arms'], saved[i]['arms'])
            if result['zeta']:
                direct, flip = [result['zeta'][mode] for mode in ('valve', 'flip')]
                self.assertEqual(direct['walks'], flip['walks'])
                self.assertAlmostEqual(direct['defect'], flip['defect'], places=11)
        self.assertGreater(direct['walks'][3], 0)
