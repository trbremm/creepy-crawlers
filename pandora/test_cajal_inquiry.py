import json
from itertools import product
from pathlib import Path
import unittest

from mendel import cajal
from pandora import cajal_inquiry as lab


class Inquiry(unittest.TestCase):
    def setUp(self):
        self.board = cajal.grow(cajal.investigator())
        self.cases = lab.worlds(1000073, 4, True)

    def test_budget_and_development(self):
        self.assertEqual(self.board["gene"]["slots"], 2)
        with self.assertRaises(ValueError):
            cajal.grow(dict(self.board["gene"], slots=3))
        self.board["motors"].reverse()
        with self.assertRaises(ValueError):
            lab.run(self.board, [])

    def test_every_fixed_pair_collides(self):
        pairs = list(product(range(3), repeat=2))
        runs = lab.run(self.board, [dict(trials=self.cases, cut=dict(fixed=p)) for p in pairs])
        for pair, result in zip(pairs, runs, strict=True):
            rows = result["rows"]
            self.assertTrue(all((r[1], r[3]) == pair for r in rows))
            self.assertEqual(len({(r[2], r[4]) for r in rows}), 1+len(set(pair)))

    def test_first_reading_changes_second_touch(self):
        pupil = json.loads((Path(__file__).resolve().parents[1] /
                            "cajal/inquiry/11.json").read_bytes())
        jobs = [dict(trials=[case], saved=pupil["checkpoint"], cut=cut)
                for cut in ({}, {"blindChoice": True}, {"erase": True}) for case in self.cases]
        runs = lab.run(self.board, jobs)
        rows = [r["rows"][0] for r in runs]
        self.assertEqual([r[1] for r in rows], [1]*12)
        self.assertEqual([r[3] for r in rows[:4]], [0, 0, 2, 2])
        self.assertEqual(len({r[3] for r in rows[4:8]}), 1)
        self.assertEqual([r[:5] for r in rows[:4]], [r[:5] for r in rows[8:]])
        self.assertEqual(lab.score(rows[:4]), 4)
        self.assertTrue(all(r[-1] == 0 for r in rows))

    def test_restart(self):
        lessons = lab.worlds(54, 16)
        whole, half = lab.run(self.board, [dict(trials=t, teach=True)
                                           for t in (lessons, lessons[:8])])
        rest, = lab.run(self.board, [dict(trials=lessons[8:], saved=half["state"], teach=True)])
        self.assertEqual(whole["rows"][8:], rest["rows"])
        self.assertEqual(whole["state"], rest["state"])
