import json
import unittest

from mendel import scholar
from pandora import mendel_spare as lab


class Spare(unittest.TestCase):
    def setUp(self):
        self.board = scholar.grow(scholar.experimental())
        self.saved = json.loads((lab.ROOT / "mendel/spare/11.json").read_bytes())["checkpoint"]

    def test_validate(self):
        with self.assertRaises(ValueError):
            scholar.grow(dict(scholar.experimental(), plan=[0]))
        with self.assertRaises(ValueError):
            scholar.grow(dict(scholar.consolidation(), plan_rate=.9))
        self.board["extra"][0]["sites"].reverse()
        with self.assertRaises(ValueError):
            lab.worker(self.board, [])

    def test_same_recipe_opposite_readings(self):
        case = lab.panel(11, 1, True)[0]
        trials = [dict(case, left=0, right=0, variable=True, target=0, mirror=m)
                  for m in (False, True)]
        live, skip, opposite, blocked = lab.worker(self.board, [
            dict(trials=trials, saved=self.saved, price=lab.PRICE, fee=lab.FEE, cut=cut)
            for cut in ({}, {"skip": True}, {"opposite": True}, {"block": True})])
        for i, row in enumerate(live["rows"]):
            self.assertEqual(row[0], row[13])
            self.assertEqual(row[0], 0)
            self.assertEqual(row[11], 2)
            self.assertEqual(row[12], (1, 4)[i])
            self.assertEqual(row[4], (2, 1)[i])
            self.assertEqual(row[6], 1)
            self.assertEqual(row[15], skip["rows"][i][4])
            self.assertEqual(row[11], opposite["rows"][i][11])
            self.assertEqual(opposite["rows"][i][6], 4)
            self.assertEqual(row[12], blocked["rows"][i][12])
        self.assertEqual(lab.totals(skip["rows"])["edit"], 1)
        self.assertEqual(lab.totals(blocked["rows"])["edit"], 0)

    def test_price_and_rollbacks(self):
        cases = lab.panel(412, 1, True)
        jobs = [dict(trials=cases, saved=self.saved, price=lab.PRICE, fee=lab.FEE, cut=cut)
                for cut in ({}, {"must": True}, {"skip": True})]
        live, always, skip = lab.worker(self.board, jobs)
        scores = [lab.totals(result["rows"]) for result in (live, always, skip)]
        self.assertEqual([s["tests"] for s in scores], [16, 96, 0])
        self.assertGreater(scores[0]["net_after_fee"], max(s["net_after_fee"] for s in scores[1:]))
        self.assertTrue(all(r[0] == r[13] for r in always["rows"]))

    def test_new_contacts_restart(self):
        trials = lab.panel(830, 1)
        job = dict(trials=trials, teach=True, price=lab.PRICE, fee=lab.FEE)
        whole, half = lab.worker(self.board, [job, dict(job, trials=trials[:48])])
        rest, = lab.worker(self.board, [dict(job, saved=half["state"], trials=trials[48:])])
        self.assertEqual(whole["state"], rest["state"])
        self.assertEqual(whole["rows"][48:], rest["rows"])
