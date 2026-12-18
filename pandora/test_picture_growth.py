import json
import unittest
from pathlib import Path

from mendel import shared_picture as dna
from .shared_browser import developmental_bundle
from .shared_picture import ROOT, session, read_png
from .picture_growth import advance

LAB = ROOT/"escher/development"


class Development(unittest.TestCase):
    def test_validate(self):
        gene = dna.developmental(11)
        for key in ("rate","quiet","patience","divide","protect","span"):
            with self.assertRaises(ValueError):
                dna.grow(dict(gene,development={**gene["development"],key:-1}))
        self.assertEqual((ROOT/"docs/picture-growth/brain.js").read_text(encoding="utf8"),developmental_bundle())

    def test_anatomy_tracks_pixels_not_age(self):
        gene = dna.developmental(11)
        blank = [255]*(80*80*3)
        dot = blank.copy()
        dot[:3] = [0]*3
        def block(rgb):
            return [dict(ports=[0,0,0],rgb=rgb)]*24
        low, high = block(blank),block(dot)
        a = advance(gene,None,[low,high,low,low,high])
        self.assertEqual([e["after"]["sites"] for e in a["events"]],[14400,14427,14427,14400,14427])
        state = advance(gene,None,[low,high,low])["saved"]
        self.assertEqual(state["quiet"][0],1)
        self.assertEqual(state["leaves"][0],1)
        self.assertEqual(len(state["weights"]),1603*48*4*4//3)
        self.assertEqual(advance(gene,state,[low,high])["saved"],a["saved"])

    def test_restored_pupil_and_cut(self):
        state = json.loads((LAB/"pupil.json").read_bytes())
        gene, saved = state["gene"],state["saved"]
        pictures = [read_png(LAB/f"{name}-3.png") for name in ("puppy","blue")]
        commands = [[0,0,0],[0,2,2]]
        self.assertEqual(session(gene,"draw",commands,saved),pictures)
        desc = session(gene,"describe",pictures[::-1],saved)
        self.assertEqual([v["ports"] for v in desc],commands[::-1])
        severed = session(gene,"describe",pictures,saved,split=True)
        self.assertTrue(all(v["ports"]==[None]*3 for v in severed))
        self.assertEqual(set(session(gene,"draw",commands[:1],saved,split=True)[0]),{255})

    def test_control_placement(self):
        for seed in (11,29,47):
            def record(arm):
                return json.loads((LAB/f"{seed}-{arm}.json").read_bytes())
            pupil, shifted, retain = map(record,("adaptive","displaced","retain"))
            self.assertTrue(pupil["restartChecked"])
            for a,b in zip(pupil["events"],shifted["events"],strict=True):
                self.assertEqual(a["after"]["contacts"],b["after"]["contacts"])
            self.assertLess(pupil["events"][2]["after"]["sites"],retain["events"][2]["after"]["sites"])
            for stage in ("0","3"):
                self.assertLess(pupil["scores"][stage]["mean"],shifted["scores"][stage]["mean"])
                self.assertEqual(pupil["scores"][stage]["teacher"],12)
