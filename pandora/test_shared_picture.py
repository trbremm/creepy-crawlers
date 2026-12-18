import json
from itertools import product
from pathlib import Path
import tempfile
import unittest

from mendel import shared_picture as dna
from .shared_picture import LAB, ROOT, caption, parse, png, read_png, session
from .shared_browser import bundle


class SharedPicture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = LAB/"connected"
        cls.state = json.loads((cls.folder/"pupil.json").read_bytes())
        cls.gene = cls.state["gene"]
        cls.saved = cls.state["saved"]
        cls.rgb = [read_png(cls.folder/f"scene-{i}.png") for i in (0,2,5)]

    def test_isolated_pixel_swap(self):
        requests = [[0,0,0],[0,2,2],[1,2,0]]
        self.assertEqual(session(self.gene,"draw",requests,self.saved),self.rgb)
        swapped = self.rgb[1][:]
        for y in range(8,72):
            start = (80*y+8)*3
            swapped[start:start+192] = self.rgb[2][start:start+192]
        rows = session(self.gene,"describe",[swapped,self.rgb[1],self.rgb[0]],self.saved)
        self.assertEqual([r["ports"] for r in rows], [[1,2,2],[0,2,2],[0,0,0]])

    def test_one_intervention_both_directions(self):
        new, = session(self.gene,"draw",[[0,2,2]],self.saved,exchange=True)
        other, = session(self.gene,"draw",[[1,2,2]],self.saved)
        self.assertLessEqual(max(abs(a-b) for a,b in zip(new,other)),1)
        rows = session(self.gene,"describe",self.rgb,self.saved,exchange=True)
        self.assertEqual([r["ports"] for r in rows],[[1,0,0],[1,2,2],[0,2,0]])

    def test_sever_and_newborn(self):
        for state,cut in ((self.saved,True),(None,False)):
            blank, = session(self.gene,"draw",[[0,0,0]],state,split=cut)
            self.assertEqual(set(blank),{255})
            answer, = session(self.gene,"describe",[self.rgb[0]],state,split=cut)
            self.assertEqual(answer["ports"],[None]*3)

    def test_genome_and_browser(self):
        with self.assertRaises(ValueError):
            dna.grow(dict(self.gene, shape=[80,80,3,4]))
        self.assertEqual(bundle(),(ROOT/"docs/shared-picture/brain.js").read_text(encoding="utf8"))

    def test_picture_format(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"anything.png"
            path.write_bytes(png(self.rgb[0]))
            self.assertEqual(read_png(path),self.rgb[0])
            path.write_bytes(b"corrupt")
            with self.assertRaises(ValueError):
                read_png(path)

    def test_commands(self):
        for ids in product(range(4),range(3),range(3)):
            self.assertEqual(parse(caption(ids)),list(ids))
        with self.assertRaises(ValueError):
            parse("Draw two puppies.")
        self.assertEqual(caption([None]*3),"Unresolved.")

    def test_grass_counterexample(self):
        from .shared_probe import probe
        recorded = json.loads((LAB/"color.json").read_bytes())
        current = probe()
        self.assertEqual(current["green"],recorded["green"])
        for key,row in current["readings"].items():
            self.assertEqual(row["ports"],recorded["readings"][key]["ports"])
        self.assertEqual(current["readings"]["greenOnly"]["caption"],"A puppy.")
