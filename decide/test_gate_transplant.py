"""Run from decide with python -B -m unittest test_gate_transplant."""
import hashlib
import unittest
import json
import numpy as np
import torch
from gate_transplant import ARMS, DEST, WEIGHTS, WORLDS, OUT, Cross, load
from transplant_scores import summarize


class Checks(unittest.TestCase):
    @torch.inference_mode()
    def test_isolated_wiring(self):
        nets = load()
        cross = Cross(20,nets)
        prev = np.zeros((20,4),dtype=np.float32)
        rng = np.random.default_rng(991)
        for t in range(10):
            fields = rng.random((20,2,2),dtype=np.float32)
            actual = cross.step(fields)
            p,s = [nets[k](torch.from_numpy(prev)).numpy() for k in ("plain","spatial")]
            expected = p.copy()
            expected[5:10,0] = s[5:10,0]
            expected[10:15,1] = s[10:15,1]
            expected[15:] = s[15:]
            np.testing.assert_allclose(actual,expected,atol=2e-6)
            prev = fields.reshape(20,4)

    def test_trials(self):
        d = json.loads((DEST/"scores.json").read_text())
        self.assertEqual(d["sha256"],hashlib.sha256(WEIGHTS.read_bytes()).hexdigest())
        self.assertFalse(set(WORLDS) & set(json.loads((OUT/"evaluation.json").read_text())["worlds"]))
        self.assertEqual(len(set(d["worlds"])),128)
        self.assertEqual(list(d["arms"]),list(ARMS))
        for b in ("1","2"):
            vals = {k:np.array(v) for k,v in d["boards"][b].items()}
            np.testing.assert_array_equal(vals["points"], vals["eaten"]-5*(vals["caught"]+vals["starved"]))
            self.assertTrue(np.all(vals["caught"]+vals["starved"]<=1))
            with np.load(DEST/f"body{b}.npz") as f:
                x = f["trace"]
                self.assertEqual(x.shape,(120,4,128,8))
                self.assertTrue(np.isfinite(x).all())
                np.testing.assert_array_equal(x[0],np.broadcast_to(x[0,0],x[0].shape))
                self.assertTrue(np.all(x[-1,:,:,1]<=vals["eaten"]))
        for s in summarize(d).values():
            e = s["effects"]
            self.assertAlmostEqual(e["flee"]["mean"]+e["rest"]["mean"],e["D-A"]["mean"])
            self.assertAlmostEqual(e["D-C"]["mean"]-e["B-A"]["mean"],e["interaction"]["mean"])
