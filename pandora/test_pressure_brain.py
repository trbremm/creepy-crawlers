"""Pressure channel, credit, motor and restart regressions."""
import json
import unittest

from .pressure_duet import cases, mendel, offline, task, ROOT, SEEDS
from .pressure_brain import cases as timing, offline as timing_run
from .pressure_value import shuffle_second


class PressureBrain(unittest.TestCase):
    def test_closed(self):
        for writer in (mendel.write,mendel.duet,mendel.value):
            self.assertRaises(ValueError,mendel.grow,dict(writer(11),first_action=0))
            self.assertRaises(ValueError,mendel.grow,dict(writer(11),ticks=[1,2]))
        self.assertNotIn("target",task(cases(1,8))["worlds"][0])

    def test_restart(self):
        gene = mendel.value(11)
        worlds = cases(13,64,False,False)
        full,half = offline(gene,[task(worlds,True), task(worlds[:32],True)])
        tail, = offline(gene,[task(worlds[32:],True,saved=half["state"])])
        self.assertEqual(full["state"],tail["state"])
        self.assertEqual(full["rows"][32:],tail["rows"])
        self.assertNotEqual(full["state"]["weights"],half["state"]["weights"])

    def test_early_shortcut(self):
        worlds = timing(360004,160,True)
        folder = ROOT/"gauss/pressure-brain"
        for seed in SEEDS:
            pupil = json.loads((folder/f"pupil-{seed}.json").read_bytes())
            rows = timing_run(seed,worlds,pupil["state"],cut=dict(mute=10))["rows"]
            self.assertEqual(len(rows),160)
            hits = sum(r["report"]==w["target"] for r,w in zip(rows,worlds))
            self.assertEqual(hits, {11:113,29:113,47:144}[seed])

    def test_forks(self):
        worlds = cases(364901,160)
        inverted = [{k:[dict(x,amplitude=-x["amplitude"]) for x in w[k]]
                     for k in ("first","second")} for w in worlds]
        for seed in SEEDS:
            root = ROOT/"gauss/pressure-value"
            pupil = json.loads((root/f"pupil-{seed}.json").read_bytes())
            poor = json.loads((root/f"poor-{seed}.json").read_bytes())
            jobs = [task(w,saved=pupil["state"],cut=cut)
                    for w,cut in [(worlds,{}),(inverted,{}),(worlds,dict(lock=True))]]
            jobs.append(task(shuffle_second(worlds,364902),saved=poor["state"]))
            live,rev,locked,unhelpful = offline(pupil["gene"],jobs)
            self.assertEqual(live,rev)
            self.assertEqual(live["state"]["weights"],pupil["state"]["weights"])
            for tag,result in (("live",live),("poor",unhelpful)):
                recorded = json.loads((root/f"{tag}-choices-{seed}.json").read_bytes())
                self.assertEqual(recorded,[[r["bought"],r["report"]] for r in result["rows"]])
            for row in live["rows"]:
                for s in row["trace"]:
                    self.assertEqual(s["requested"],s["delivered"])
                    self.assertEqual(s["requested"],max(s["allowed"],key=s["loads"].__getitem__))
            self.assertTrue(all(s["field"]==[0,0] for r in locked["rows"] for s in r["trace"]))
            self.assertEqual(sum(r["report"]==w["target"]
                                 for r,w in zip(locked["rows"],worlds)),80)
