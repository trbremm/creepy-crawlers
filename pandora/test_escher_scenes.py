import json
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree as ET

from escher.words import read
from mendel import escher
from pandora.escher_scenes import ROOT, build, draw, pages


class Pictures(unittest.TestCase):
    def test_ports(self):
        gene = escher.scenes()
        self.assertEqual(escher.say_back(escher.grow(gene)),gene)
        for override in (dict(answers=[]),dict(actions=14),dict(format="escher-v1")):
            with self.assertRaises(ValueError):
                escher.grow(dict(gene,**override))
        self.assertEqual(read("a fly"),read("Unseen adjective FLY"))
        # The three address banks receive every known token, even distractors.
        self.assertTrue(all([y%3 for _,y in read(w)]==[0,1,2] for w in ["watch","fruit","fly"]))

    def test_cards(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            report = build(out)
            goals = [g for _,_,g in pages()]
            for row in report["runs"]:
                self.assertEqual(row["plans"],report["dictionary"])
                self.assertEqual((row["correct"],row["frozen"],row["split"],row["flips"]),(17,0,0,4))
                self.assertEqual([i for i,(g,p) in enumerate(zip(goals,row["plans"]),1) if g!=p],[2,18,19])
                self.assertTrue(all(g.split()[:2]==p.split()[:2] for g,p in zip(goals,row["plans"])))
            cards = sorted(out.glob("[0-9][0-9].svg"))
            self.assertEqual(len(cards),28)
            self.assertEqual(len({p.read_bytes() for p in cards[:20]}),20)
            for card in cards:
                doc = ET.parse(card).getroot()
                self.assertEqual(doc.get("viewBox"),"0 0 240 120")
                self.assertFalse(doc.findall(".//{*}text"))
                self.assertEqual(card.read_text(),(ROOT/"escher/scenes"/card.name).read_text())
            for i in range(20,28,2):
                self.assertNotEqual(cards[i].read_bytes(),cards[i+1].read_bytes())
            with self.assertRaises(ValueError):
                draw("neutrino",out,out/"missing.svg")
            self.assertFalse((out/"missing.svg").exists())
            self.assertEqual(draw("A spider follows fruit",out,out/"new.svg"),"spider fruit chase")
