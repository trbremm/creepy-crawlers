import json
import unittest

from mendel import gauss
from .gauss import ROOT, SEEDS, cases, offline, reference, score


class Gauss(unittest.TestCase):
    def test_closed_genome(self):
        for extra in (dict(first_move=1), dict(lanes=8), dict(seed=True)):
            with self.assertRaises(ValueError):
                gauss.grow(dict(gauss.write(11), **extra))

    def test_grid_and_seeds(self):
        train = cases(11, 12)
        exam = cases(100001, 12, True)
        self.assertTrue({s for w in train for s in w["seeds"]}.isdisjoint(
            s for w in exam for s in w["seeds"]))
        for w in exam:
            sd, shift, _ = reference(w)
            self.assertAlmostEqual(reference(dict(w, scale=0))[0], sd)
            self.assertAlmostEqual(reference(dict(w, starts=[1]*24))[1], shift)
            self.assertLess(reference(dict(w, n=2*w["n"]))[1], shift)

    def test_frozen(self):
        folder = ROOT/"gauss"/"paired"
        worlds = cases(100001, 160, True)
        for seed in SEEDS:
            pupil = json.loads((folder/f"pupil-{seed}.json").read_bytes())
            def run(**options):
                return offline(pupil["gene"], saved=pupil["state"], worlds=worlds, **options)["rows"]
            rows = run()
            self.assertEqual(score(worlds, rows)["correct"], 160)
            self.assertEqual(score(worlds, rows)["useful"], 160)
            for row in rows:
                for step in row["readings"]:
                    self.assertEqual(step["delivered"], max(step["allowed"], key=step["loads"].__getitem__))
            self.assertEqual(score(worlds, run(cut={"split": True}))["correct"], 40)
            self.assertEqual(score(worlds, run(swap=True), True)["correct"], 80)
            self.assertTrue(all(len(r["path"]) <= 1 for r in run(budget=1)))

    def test_restart_and_learning(self):
        gene = gauss.write(11)
        worlds = cases(7, 40)
        first = offline(gene, worlds=worlds[:20], teach=True)
        second = offline(gene, worlds=worlds[20:], saved=first["state"], teach=True)
        whole = offline(gene, worlds=worlds, teach=True)
        self.assertNotEqual(first["state"]["weights"], second["state"]["weights"])
        self.assertEqual(whole["state"], second["state"])
        self.assertEqual(whole["rows"], first["rows"]+second["rows"])
