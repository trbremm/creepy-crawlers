"""Receiver controls for four sources on shared tissue."""
import copy
import json
import unittest

from library.methods import clockless as c


class Clockless(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = json.loads(c.DATA.read_bytes())

    def test_stream(self):
        readers = [(3, 4), (3, 4), (6, 7), (7, 8)]
        def replay(path):
            return list(c.receive(path, readers, (1, 2), [2, 3, 0, 1]))
        self.assertEqual(replay(range(9)), [0, 2])
        self.assertEqual(replay(range(3, 9)), [1, 2])
        self.assertEqual(replay(range(2)), [])
        self.assertEqual(list(c.receive([1, 2], [(1, 2)], (1, 2), [2])), [])

    def test_masks(self):
        self.assertEqual([r['seed'] for r in self.rows], list(range(141, 165)))
        for row in self.rows:
            self.assertEqual(sum(row['crossings']), 512)
            ids = c.choose(row, 'specific')
            for split, groups in enumerate(row['history']):
                for hist, edge in zip(groups, row['edges']):
                    mask = 0
                    for val in hist.values():
                        self.assertFalse(mask & int(val, 16))
                        mask |= int(val, 16)
                    self.assertEqual(mask, int(edge[2+split], 16))
                for writer in row['writers']:
                    for i, flag in zip(ids, writer[1+split]):
                        m = int(row['edges'][i][2+split], 16) if i >= 0 else 0
                        self.assertFalse(int(flag, 16) & ~m)

    def test_held_out_counts_do_not_choose_wiring(self):
        for row in self.rows:
            blank = copy.deepcopy(row)
            for e in blank['edges']:
                e[3] = '0'
            for w in blank['writers']:
                w[2] = ['0']*4
            self.assertEqual(c.choose(row, 'joint'), c.choose(blank, 'joint'))
            self.assertEqual(c.flagged(row, 'flag')[1:], c.flagged(blank, 'flag')[1:])

    def test_merge_and_transfer(self):
        row = self.rows[3]
        self.assertEqual(c.choose(row, 'specific'), (13, 15, 13, 5))
        self.assertEqual(row['history'][1][13], {'521': hex(c.LABELS[0] | c.LABELS[2])})
        self.assertEqual(c.correct(c.flagged(row, 'flag')[0]), 511)
        fresh = c.report(self.rows[12:])
        for name, result in fresh.items():
            if name == 'junctions':
                continue
            t = result['total']
            self.assertEqual(t['sign'], 16*t['right'] + 8*t['wrong'])
            self.assertEqual(sum(t[k] for k in ('wrong','right','multiple','missed')), 6144)
        self.assertEqual(fresh['flag']['total']['right'], 5828)
        self.assertEqual(fresh['drop']['total']['right'], 5683)
