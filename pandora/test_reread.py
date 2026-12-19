import json
import unittest

from .reread import LAB, fit, split, session, test as examine
from .read_gate import calibrate


class RepeatedRead(unittest.TestCase):
    def setUp(self):
        self.pupil = json.loads((LAB/"11-learned.json").read_bytes())
        self.gene = self.pupil["gene"]

    def test_restart_after_every_probe(self):
        trial = split(11)[1][0]
        state = session(self.gene, [dict(reset=True, observations=trial["observations"], count=0)],
                        self.pupil)["saved"]
        for pause in (0, 1, 257):
            after = session(self.gene, [dict(observations=[], delay=pause, count=1)], state)
            self.assertEqual(after["results"], [[sum(trial["answers"], [])]])
            self.assertEqual(after["saved"], state)
            state = after["saved"]

    def test_gate_and_motor_refit(self):
        fresh = fit(11, "nine")
        self.assertEqual(fresh, {k:v for k,v in self.pupil.items() if k!="protect"})
        self.assertTrue(calibrate(fresh)["protect"])
        self.assertFalse(calibrate(fresh, True)["protect"])

    def test_gate_causality(self):
        rows = split(11)[1][:6]
        good = examine(self.pupil, rows)
        bad = examine(dict(self.pupil, protect=False), rows)
        self.assertEqual(good["protected"]["complete"], 6)
        self.assertEqual(bad["protected"]["intact"], 0)
        self.assertEqual(good["protected"]["cut"], 0)

    def test_untrained_gate_allows_writes(self):
        state = {k:v for k,v in self.pupil.items() if k!="protect"}
        stream = split(11)[1][0]["observations"]
        episode = dict(reset=True, observations=stream, count=0)
        before = session(self.gene, [episode], state)["saved"]
        after = session(self.gene, [dict(episode, count=1)], state)["saved"]
        self.assertNotEqual(before["field"], after["field"])

    def test_cut_from_same_post_edit_field(self):
        from .reread import dna, worker
        row = split(11)[1][0]
        pair, = worker(dict(board=dna.grow(self.gene), links=self.pupil["links"],
                            protect=self.pupil["protect"], streams=[row["observations"]]))
        for trial, protected in zip(pair, (True, False), strict=True):
            self.assertEqual(trial["same"], protected)
            self.assertEqual(trial["cutFirst"], [None] * 9)
            self.assertEqual(trial["cutStable"], protected)

    def test_unknown_schedule(self):
        with self.assertRaises(ValueError):
            from .seam_school import dna
            dna.grow(dict(self.gene, parallel="unknown"))
