import json
from pathlib import Path
import unittest

from mendel import cajal
from pandora import cajal_stop as lab


class Stopping(unittest.TestCase):
    def setUp(self):
        self.board = cajal.grow(cajal.branching(29))
        self.cases = lab.worlds(1000073, 8, True)
        self.root = Path(__file__).resolve().parents[1] / "cajal"
        self.saved = json.loads((self.root / "stopping/29.json").read_bytes())["checkpoints"]

    def test_validate(self):
        with self.assertRaises(ValueError):
            cajal.grow(dict(self.board["gene"], stop=1))
        self.board["centres"].reverse()
        with self.assertRaises(ValueError):
            lab.run(self.board, [])

    def test_paid_stop_and_same_price_control(self):
        job = dict(saved=self.saved["live"], trials=self.cases, price=.12)
        live, fixed, free, costly, rebilled, split = lab.run(self.board, [
            job, dict(job, cut={"count": 3}), dict(job, saved=self.saved["free"], price=0),
            dict(job, saved=self.saved["costly"], price=.4), dict(job, price=.4),
            dict(job, cut={"split": True})])
        self.assertEqual(lab.summary(live["rows"])["counts"], [0, 2, 2, 4, 0])
        self.assertEqual(lab.summary(live["rows"])["correct"], 8)
        self.assertGreater(lab.summary(live["rows"])["mean_net"], lab.summary(fixed["rows"])["mean_net"])
        self.assertTrue(all(len(r[1]) == 4 for r in free["rows"]))
        self.assertTrue(all(not r[1] for r in costly["rows"]))
        self.assertEqual([r[:3] for r in live["rows"]], [r[:3] for r in rebilled["rows"]])
        self.assertEqual(lab.summary(split["rows"])["correct"], 1)
        for r, trace in zip(live["rows"], live["examples"], strict=True):
            self.assertEqual([x["action"] for x in trace], [a for a, _ in r[1]]+[r[2]+4])

    def test_unequal_branch_failure(self):
        rows = lab.run(self.board, [dict(trials=lab.uneven(self.cases, 2), price=.12,
                                         saved=self.saved["live"])])[0]["rows"]
        self.assertEqual(rows[1][0], 1)
        self.assertEqual(rows[1][2], 0)
        self.assertEqual(len(rows[1][1]), 1)

    def test_restart_and_charge(self):
        trials = lab.worlds(752, 80)
        job = dict(trials=trials, price=.12, teach=True)
        whole, half, free = lab.run(self.board, [
            job, dict(job, trials=trials[:40]), dict(job, price=0)])
        rest, = lab.run(self.board, [dict(job, saved=half["state"], trials=trials[40:])])
        self.assertEqual(whole["rows"][40:], rest["rows"])
        self.assertEqual(whole["state"], rest["state"])
        self.assertNotEqual(whole["state"]["weights"], free["state"]["weights"])

    def test_paid_reference_only_rescales_a(self):
        from pandora.cajal_calibration import score
        trials = lab.uneven(self.cases, 2)
        refs = [dict(w, mask=0, noise=[0]*4) for w in trials]
        order = [[3, 0]]*8
        job = dict(saved=self.saved["live"], trials=trials, price=.12)
        plain, pulse = lab.run(self.board, [
            dict(job, cut=dict(sequences=order)),
            dict(job, cut=dict(sequences=order, references=refs))])
        for w, row, before, after in zip(trials, pulse["rows"], plain["examples"],
                                         pulse["examples"], strict=True):
            self.assertEqual(before[:2], after[:2])
            self.assertEqual(before[2]["field"][1:], after[2]["field"][1:])
            gain = w["gain"]*len(w["paths"][0])/w["width"]
            self.assertAlmostEqual(after[2]["field"][0], 1+row[1][1][1]/gain)
        paid = score(pulse["rows"], 1)
        self.assertEqual(paid["taps"], 24)
        self.assertAlmostEqual(paid["net"], paid["exact"]/8-.36)
