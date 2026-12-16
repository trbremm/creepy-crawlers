"""A change in waiting time without changing the returning key."""
import json
import subprocess
import unittest
from .aster_survival import aster, mendel, FILES, ROOT


def sense(directions, scramble=False, final=.01, **cut):
    cmd = aster.core_command("aster")
    cmd[2:2] = ["--allow-fs-read="+f for f in FILES]
    cmd[-1] = cmd[-1].replace("./volumes/aster.mjs","./volumes/aster_survival.mjs")
    samples = [dict(t=(-1)**i*900 if scramble else i/10,light=35,velocity=[final if i==len(directions)-1 else .01,0],
                    ports=dict(velocity=[final if i==len(directions)-1 else .01,0],applied_roll=[.02*d,0]))
               for i,d in enumerate(directions)]
    data = json.dumps(dict(board=mendel.grow(mendel.write()),samples=samples,cut=cut))
    out = json.loads(subprocess.check_output(cmd,cwd=ROOT,input=data.encode()))
    assert not out["attempts"]
    return out


class Survival(unittest.TestCase):
    def test_closed(self):
        gene = mendel.write()
        gene["resonance"]["age"] = 1
        with self.assertRaises(ValueError):
            mendel.grow(gene)

    def test_clock(self):
        seq = [1,1,-1,1,1,-1,-1]*3
        run = sense(seq)
        self.assertEqual(run,sense(seq,scramble=True))
        state = run["state"]["survival"]
        self.assertTrue(state["history"])
        for h in state["sleep"]:
            self.assertEqual(set(h),{"away","tag","key","direction","amplitude"})
        self.assertTrue(any(w["weight"]!=1 for r in run["rows"] for w in r["wakes"]))
        self.assertTrue(all(w["weight"]==1 for r in sense(seq,equal=True)["rows"] for w in r["wakes"]))

    def test_no_outcome_leak(self):
        seq = [1,1,-1,1,-1,1,-1,1]
        a = sense(seq)["rows"][-1]["wakes"][0]
        b = sense(seq,final=-.02)["rows"][-1]["wakes"][0]
        self.assertEqual(a["strength"],b["strength"])
        self.assertEqual(a["weight"],b["weight"])
        self.assertNotEqual(a["credit"],b["credit"])

    def test_cuts(self):
        seq = [1,1,-1,1,-1,1]
        self.assertEqual(sense(seq,freeze=True)["state"]["survival"]["sleep"],[])
        self.assertTrue(all(r["speed"]==0 for r in sense(seq,motor=True)["rows"]))
