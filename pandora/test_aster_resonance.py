"""A change in waiting time without changing the returning key."""
import json
import subprocess
import unittest
from .aster_resonance import aster, mendel, FILES, ROOT


def sense(directions, **cut):
    cmd = aster.core_command("aster")
    cmd[2:2] = ["--allow-fs-read="+f for f in FILES]
    cmd[-1] = cmd[-1].replace("./volumes/aster.mjs","./volumes/aster_resonance.mjs")
    samples = [dict(t=i/10,light=35,velocity=[.01,0],
                    ports=dict(velocity=[.01,0],applied_roll=[.02*d,0]))
               for i,d in enumerate(directions)]
    data = json.dumps(dict(board=mendel.grow(mendel.write()),samples=samples,cut=cut))
    out = json.loads(subprocess.check_output(cmd,cwd=ROOT,input=data.encode()))
    assert not out["attempts"]
    return out


class Resonance(unittest.TestCase):
    def test_closed(self):
        gene = mendel.write()
        gene["resonance"]["wake_schedule"] = [5]
        with self.assertRaises(ValueError):
            mendel.grow(gene)

    def test_return(self):
        for gap in (1,9,47):
            rows = sense([1,1]+[-1]*gap+[1])["rows"]
            self.assertFalse(any(r["wakes"] for r in rows[:-1]))
            wake, = rows[-1]["wakes"]
            self.assertAlmostEqual(wake["age"],(gap+1)/10)
            self.assertAlmostEqual(wake["similarity"],1.)
        self.assertFalse(any(r["wakes"] for r in sense([1]*40)["rows"]))

    def test_cuts(self):
        events = [1,1,1,-1,1,-1,1,-1]
        run = sense(events)
        self.assertTrue(run["state"]["resonance"]["history"])
        self.assertTrue(any(run["state"]["timing"]["weights"]))
        cold = sense(events,freeze=True)
        self.assertEqual(cold["state"]["resonance"]["sleep"],[])
        self.assertTrue(all(r["speed"]==0 for r in sense(events,motor=True)["rows"]))
