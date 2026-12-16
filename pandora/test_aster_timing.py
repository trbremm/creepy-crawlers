"""One-step causal probes independent of the twin score."""
import json
import subprocess
import unittest
from copy import deepcopy
from .aster_timing import aster, mendel, FILES, ROOT


def sense(board,samples,saved=None,**cut):
    cmd = aster.core_command("aster")
    cmd[2:2] = ["--allow-fs-read="+f for f in FILES]
    cmd[-1] = cmd[-1].replace("./volumes/aster.mjs","./volumes/aster_timing.mjs")
    data = json.dumps(dict(board=board,samples=samples,saved=saved,cut=cut))
    out = json.loads(subprocess.check_output(cmd,cwd=ROOT,input=data.encode()))
    assert not out["attempts"]
    return out


class Timing(unittest.TestCase):
    def setUp(self):
        self.board = mendel.grow(mendel.write())
        self.samples = [dict(t=i/10,light=35,velocity=[x,0],
                             ports=dict(velocity=[x,0],applied_roll=[.02,0]))
                        for i,x in enumerate([0,.001,.002,.003,.001,.017,.02,.02])]

    def test_closed(self):
        card = mendel.write()
        card["timing"]["phase_answers"] = [1]
        with self.assertRaises(ValueError):
            mendel.grow(card)

    def test_shadow(self):
        before = sense(self.board,self.samples[:4])["state"]
        after = sense(self.board,self.samples[4:5],before)["state"]
        sibling = deepcopy(after)
        for k in ("even","odd"):
            sibling["aster"][k] = before["aster"][k]
        real = sense(self.board,self.samples[5:6],after)["rows"][0]
        omitted = sense(self.board,self.samples[5:6],sibling)["rows"][0]
        self.assertAlmostEqual(real["timing"]["omitted"],omitted["aster"]["error"],places=13)
        self.assertNotEqual(real["timing"]["actual"],real["timing"]["omitted"])

    def test_credit_delay(self):
        real = sense(self.board,self.samples)
        locked = sense(self.board,self.samples,lock=True)
        # The first write is at the peak, where the phase derivative is zero.
        self.assertEqual(real["rows"][:4],locked["rows"][:4])
        self.assertNotEqual(real["rows"][4]["timing"]["phase"],locked["rows"][4]["timing"]["phase"])
        self.assertEqual(locked["state"]["timing"]["weights"],[0]*7)
        self.assertGreater(sum(abs(x) for x in real["state"]["timing"]["weights"]),0)
        frozen = sense(self.board,self.samples,freeze=True)
        self.assertEqual(frozen["state"]["aster"]["writes"],0)
        self.assertTrue(all(r["speed"]==0 for r in sense(self.board,self.samples,motor=True)["rows"]))
