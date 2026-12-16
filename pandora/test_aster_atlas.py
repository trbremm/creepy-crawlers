"""Receptor controls, outcome isolation and exact recovery of the parent."""
import json
import subprocess
import unittest
from .aster_atlas import aster, mendel, FILES, ROOT



def sense(directions, parent=False, final=.01, **cut):
    cmd = aster.core_command("aster")
    cmd[2:2] = ["--allow-fs-read="+f for f in FILES]
    cmd[-1] = cmd[-1].replace("./volumes/aster.mjs","./volumes/aster_survival.mjs" if parent else "./volumes/aster_atlas.mjs")
    samples = [dict(t=i/10,light=35,velocity=[final if i==len(directions)-1 else .01,0],
                    ports=dict(velocity=[final if i==len(directions)-1 else .01,0],applied_roll=[.02*d,0]))
               for i,d in enumerate(directions)]
    writer = mendel
    data = json.dumps(dict(board=writer.grow(writer.write()),samples=samples,cut=cut))
    out = json.loads(subprocess.check_output(cmd,cwd=ROOT,input=data.encode()))
    assert not out["attempts"]
    return out


class Atlas(unittest.TestCase):
    def test_closed(self):
        gene = mendel.write()
        gene["atlas"]["depth"] = 3
        with self.assertRaises(ValueError):
            mendel.grow(gene)

    def test_cuts(self):
        seq = [1,1,-1,1,-1,-1,1]*3
        a = sense(seq,muteChart=True)
        sites = a["state"].pop("atlasSites")
        self.assertEqual(a["state"],sense(seq,parent=True)["state"])
        self.assertTrue(all(r["speed"]==0 for r in sense(seq,motor=True)["rows"]))
        cold = sense(seq,freeze=True)
        self.assertFalse(any(any(r["w"]) for s in cold["state"]["atlasSites"]
                             for h in s for r in h["readers"]))
        self.assertTrue(any(any(r["w"]) for r in sites[0][0]["readers"]))
        single = sense(seq,rootsOnly=True)["state"]["atlasSites"]
        self.assertTrue(all(h["pick"] in (-1,0,4,8) for site in single for h in site))

    def test_outcome(self):
        seq = [1,1,-1,1,-1,1]*3
        a,b = [sense(seq,final=x,record=True)["rows"][-1]["chart"] for x in [.01,-.02]]
        self.assertEqual(a["pressure"],b["pressure"])
        self.assertEqual([o["x"] for o in a["observations"]],[o["x"] for o in b["observations"]])
        self.assertNotEqual(a["observations"][0]["y"],b["observations"][0]["y"])
