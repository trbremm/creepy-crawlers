"""Audit disjointness and replay the key decisions in a new worker."""
import json
import unittest
from .escher_mosaic import ROOT, SEEDS, school, edits, orbit, worker, escher

OUT = ROOT / "escher/mosaic"


def read(name):
    return json.loads((OUT/(name+".json")).read_text())


class Mosaic(unittest.TestCase):
    def test_isolation(self):
        practice = {view for f,_ in school() for _,_,d in edits(f) for view in orbit(d)}
        rows = read("cases")
        self.assertEqual(len(rows),305)
        self.assertEqual(sum(r["bend_overlap"] for r in rows),3)
        for row in rows:
            self.assertNotIn(tuple(row["frame"]),practice)
            self.assertEqual(tuple(row["pixels"]) in practice,row["bend_overlap"])

    def test_cuts(self):
        rows = read("cases")
        for seed in SEEDS:
            pupil = read(f"{seed}-memory")
            results = read(f"{seed}-results")
            self.assertEqual(results["raw"],results["cut"])
            self.assertEqual(results["live"],results["rule"])
            for i,row in enumerate(rows):
                if row["detail"]=="straight":
                    self.assertEqual(results["live"][i]["paper"],row["frame"])
            ids = [2,269,1,261,16,0]
            job = dict(mode="live",ink=pupil["ink"],reader=pupil["reader"],
                       frames=[rows[i]["pixels"] for i in ids])
            fresh, = worker(escher.grow(pupil["gene"]),[job])
            self.assertEqual(fresh,[results["live"][i] for i in ids])
