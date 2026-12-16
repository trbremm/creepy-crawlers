import json
import subprocess
import unittest
from .pressure import ROOT, dna


def restart(save=None):
    board=dna.grow(dna.write())
    return json.loads(subprocess.check_output(
        ["node","--permission","--allow-fs-read=docs/frankenbolt","--allow-fs-read=docs/sphero",
         "--allow-fs-read=pandora/pressure_restart.mjs","pandora/pressure_restart.mjs"],
        cwd=ROOT,input=json.dumps(dict(board=board,save=save)).encode()))


class Development(unittest.TestCase):
    def test_mid_trace(self):
        full=restart()
        self.assertIsNotNone(full["checkpoint"])
        self.assertIsNotNone(full["event"])
        self.assertTrue(any(s["wait"]>0 for s in full["checkpoint"]["law"]["sites"]))
        resumed=restart(full["checkpoint"])
        self.assertEqual(full["event"],resumed["event"])
        self.assertEqual(full["digest"],resumed["digest"])
