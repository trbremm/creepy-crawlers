import json
import unittest

from mendel import scholar
from pandora import mendel_school as lab


class MendelSchool(unittest.TestCase):
    def setUp(self):
        self.board = scholar.grow(scholar.write())
        self.saved = json.loads((lab.ROOT / "mendel/school/11.json").read_bytes())["checkpoint"]

    def test_validate_inheritance_and_edit(self):
        with self.assertRaises(ValueError):
            scholar.grow(dict(scholar.write(), answer=4))
        for value in (True, 3, -1, 1.5):
            with self.assertRaises(ValueError):
                scholar.fork(0, False, value)
        self.assertEqual(scholar.inherit(3, 4, 1), 5)
        self.assertEqual(scholar.inherit(3, 4, 2), 7)
        self.board["banks"][0]["sites"].reverse()
        with self.assertRaises(ValueError):
            lab.worker(self.board, [])

    def test_exact_fork_comparison(self):
        panel = lab.panel(173, 1, True)
        jobs = [dict(trials=panel, saved=self.saved, price=lab.PRICE, cut=cut)
                for cut in ({}, {"alone": True}, {"reverse": True}, {"split": True})]
        live, alone, reverse, split = lab.worker(self.board, jobs)
        score = lab.score(live["rows"])
        self.assertEqual((score["asked"], score["anatomy"], score["edit"]), (24, 96, 88))
        self.assertEqual(lab.score(alone["rows"])["asked"], 0)
        self.assertLess(lab.score(alone["rows"])["edit"], score["edit"])
        self.assertLess(lab.score(split["rows"])["edit"], score["edit"])
        for w, row, changed in zip(panel, live["rows"], reverse["rows"], strict=True):
            self.assertEqual(row[:3], changed[:3])
            informative = w["variable"] and bool(row[0]&1) != bool(row[0]&4)
            self.assertEqual(row[2] is not None, informative)
            if informative:
                self.assertEqual(row[2], row[0])
                self.assertNotEqual(row[3], changed[3])

    def test_invisible_orientation(self):
        sample = lab.panel(5, 1, True)[0]
        trials = [dict(sample, left=0, right=0, variable=True, target=0, mirror=m)
                  for m in (False, True)]
        result, = lab.worker(self.board, [dict(trials=trials, saved=self.saved, price=lab.PRICE)])
        first, second = result["rows"]
        self.assertEqual(first[:6], second[:6])
        self.assertNotEqual(first[6], second[6])
        self.assertEqual(first[8]+second[8], 1)

    def test_restart(self):
        trials = lab.panel(11, 1)
        job = dict(trials=trials, teach=True, price=lab.PRICE)
        whole, half = lab.worker(self.board, [job, dict(job, trials=trials[:48])])
        rest, = lab.worker(self.board, [dict(job, saved=half["state"], trials=trials[48:])])
        self.assertEqual(whole["state"], rest["state"])
        self.assertEqual(whole["rows"][48:], rest["rows"])
