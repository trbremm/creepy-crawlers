import json
import unittest

from mendel import shared_picture as dna
from .look_report import LAB, study
from .picture_noise import expose
from .shared_picture import read_png, session


class PaidCamera(unittest.TestCase):
    def test_equal_means_cut_and_reorder(self):
        gene = dna.developmental(11,"ask")
        base = dict(rgb=[127]*19200,ports=[0,0,0])
        checks = expose([base],range(360),"fixed",11)[0]
        rows = [checks]*6+[base]*18

        def ask(batch, price=.08, **options):
            return session(gene,"request",dict(rows=[dict(rgb=r["rgb"]) for r in batch],
                                               price=price),**options)["ids"]

        self.assertEqual(ask(rows),list(range(6)))
        self.assertEqual(ask(rows[::-1]),list(range(18,24)))
        self.assertEqual(ask(rows,split=True),[])
        self.assertEqual(ask(rows,.4),[])
        self.assertEqual(ask([checks]*24),[])

    def test_blind_replay(self):
        for plans,trial in study():
            self.assertTrue(set(trial["affected"]) <= set(plans["live"]))
            self.assertEqual(plans["cut"],[])
            arms = trial["results"]["repeat"]
            self.assertEqual(arms["live"]["errors"],arms["none"]["errors"])
            self.assertGreater(arms["live"]["loss"],arms["none"]["loss"])
            self.assertEqual(plans["raw"],plans["live"])

    def test_cold_memory(self):
        pupil = json.loads((LAB/"pupil.json").read_bytes())
        gene,state = pupil["gene"],pupil["saved"]
        images = [read_png(LAB/"live.png")]
        self.assertEqual(session(gene,"draw",[[0,0,0]],state),images)
        self.assertEqual(session(gene,"describe",images,state)[0]["ports"],[0,0,0])
