"""Nested reader controls and exact recovery of the previous field."""
import json
import subprocess
import unittest
from .aster_turtles import aster, mendel, FILES, ROOT
from mendel import aster_turtles_port


def sense(directions, parent=False, distal=False, **cut):
    cmd = aster.core_command("aster")
    cmd[2:2] = ["--allow-fs-read="+f for f in FILES]
    cmd[-1] = cmd[-1].replace("./volumes/aster.mjs","./volumes/aster_survival.mjs" if parent else "./volumes/aster_turtles.mjs")
    samples = [dict(t=i/10,light=35,velocity=[.01,0],
                    ports=dict(velocity=[.01,0],applied_roll=[.02*d,0]))
               for i,d in enumerate(directions)]
    writer = aster_turtles_port if distal else mendel
    data = json.dumps(dict(board=writer.grow(writer.write()),samples=samples,cut=cut))
    out = json.loads(subprocess.check_output(cmd,cwd=ROOT,input=data.encode()))
    assert not out["attempts"]
    return out


class Turtles(unittest.TestCase):
    def test_distal(self):
        gene = aster_turtles_port.write()
        gene["reader"]["distal"] = False
        with self.assertRaises(ValueError):
            aster_turtles_port.grow(gene)
        run = sense([1,1,-1,1,-1,-1,1]*4,distal=True)
        self.assertTrue(any(r["nested"]["pressure"]>0 for r in run["rows"]))
        for r in run["rows"]:
            for e in r["nested"]["events"]:
                self.assertLess(e["answers"][0]*e["answers"][1],0)
                self.assertLessEqual(len(e["path"]),1)
                self.assertGreaterEqual(e["strain"],2.5)

    def test_closed(self):
        gene = mendel.write()
        gene["reader"]["depth"] = 20
        with self.assertRaises(ValueError):
            mendel.grow(gene)

    def test_no_return_no_growth(self):
        a = sense([1]*24)
        self.assertFalse(any(t["children"] for t in a["state"]["trees"]))
        self.assertFalse(any(r["nested"]["pressure"] for r in a["rows"]))

    def test_cut(self):
        seq = [1,1,-1,1,-1,-1,1]*4
        a = sense(seq,prebuilt=True,muteTree=True)
        b = sense(seq,parent=True)
        nodes = a["state"].pop("trees")
        self.assertEqual(a["state"],b["state"])
        self.assertTrue(all(c["children"] for h in nodes for c in h["children"]))
        self.assertTrue(any(any(h["slow"]) for h in nodes))
        self.assertTrue(all(r["speed"]==0 for r in sense(seq,motor=True)["rows"]))
        cold = sense(seq,freeze=True)
        self.assertFalse(any(any(h["slow"]) for h in cold["state"]["trees"]))
