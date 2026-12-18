import json
import unittest

from mendel import shared_picture as dna
from .picture_growth import advance
from .picture_noise import expose, pixels
from .shared_browser import developmental_bundle
from .shared_picture import ROOT, session, read_png

LAB = ROOT/"escher/noise"


class Competition(unittest.TestCase):
    def test_live_swap(self):
        # A weaker repeatable detail competes with a stronger unstable one.
        rows = [dict(ports=[i%2,0,0],rgb=[127]*19200) for i in range(24)]
        rows = expose(rows,range(960),"linked",11)
        views = []
        for row in rows:
            rgb = row["rgb"]
            for r in range(360,960):
                for p in pixels(r):
                    for k in range(3):
                        rgb[3*p+k] = 63 + rgb[3*p+k]//2
            view = rgb.copy()
            for r in range(360):
                for p in pixels(r):
                    view[3*p:3*p+3] = [254-rgb[3*p]]*3
            views.append(view)
        def run(other):
            result = advance(dna.developmental(11,"agreement"),None,[dict(rows=rows,views=other)])
            return result["saved"]["leaves"]
        self.assertEqual(sum(run([r["rgb"] for r in rows])[:360]),360)
        self.assertEqual(run(views),[0]*360+[1]*600+[0]*640)

    def test_restore_and_cut(self):
        self.assertEqual((ROOT/"docs/picture-noise/brain.js").read_text(encoding="utf8"),
                         developmental_bundle(True))
        data = json.loads((LAB/"views/pupil.json").read_bytes())
        gene, state = data["gene"], data["saved"]
        images = [read_png(LAB/"views/fresh-agreement.png")]
        self.assertEqual(session(gene,"draw",[[0,0,0]],state),images)
        self.assertEqual(session(gene,"describe",images,state)[0]["ports"],[0,0,0])
        self.assertEqual(session(gene,"describe",images,state,split=True)[0]["ports"],[None]*3)

    def test_replay_and_recovery(self):
        for seed in (11,29,47):
            first = json.loads((LAB/f"{seed}.json").read_bytes())["results"]["linked"]["predict"]
            second = json.loads((LAB/f"views/{seed}.json").read_bytes())
            self.assertTrue(first["restart"])
            self.assertLessEqual(first["return"]["nuisance"],1)
            for name in ("repeat-average","repeat-agreement"):
                self.assertEqual(second[name]["divided"],first["divided"])
                self.assertEqual(second[name]["errors"],first["errors"])
            for name in ("fresh","moving"):
                a, b = second[name+"-agreement"], second[name+"-average"]
                self.assertLess(a["outside"],b["outside"])
                self.assertLess(a["mean"],b["mean"])
