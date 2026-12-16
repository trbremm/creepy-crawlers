"""Independent checks for the seed 29 baseline and fear intervention."""
import json
import unittest
import numpy as np
import torch
from fear_cross import Split, DEST, WORLDS, OUT, load, verify
from fear_scores import analyze


class FearTests(unittest.TestCase):
    def test_endpoints(self):
        verify()

    @torch.inference_mode()
    def test_independent_inputs(self):
        nets = load()
        gate = Split(64,nets)
        fields = np.random.default_rng(515).random((64,2,2),dtype=np.float32)
        gate.step(fields)
        actual = gate.step(np.zeros_like(fields))
        x = torch.from_numpy(fields.reshape(-1,4))
        zero = x.clone()
        zero[:,2] = 0
        p,s = nets["plain"],nets["spatial"]
        delta = (s(zero)-p(zero))[:,0].numpy()
        expected = p(x).numpy()
        expected[16:32,0] += delta[16:32]
        expected[32:,0] = s(x)[32:,0].numpy()
        expected[32:48,0] -= delta[32:48]
        np.testing.assert_allclose(gate.raw,expected[:,0],atol=2e-6)
        np.testing.assert_allclose(actual,expected.clip(0,1),atol=2e-6)

    def test_evidence(self):
        d = json.loads((DEST/"scores.json").read_text())
        previous = json.loads((OUT/"transplant/scores.json").read_text())
        self.assertEqual(d["sha256"],previous["sha256"])
        self.assertFalse(set(d["worlds"]) & set(previous["worlds"]))
        self.assertEqual(d["worlds"],WORLDS)
        for b in ("1","2"):
            v = {k:np.array(a) for k,a in d["boards"][b].items()}
            np.testing.assert_array_equal(v["points"],v["eaten"]-5*(v["caught"]+v["starved"]))
            with np.load(DEST/f"limits{b}.npz") as f:
                ticks,lo,hi,above = f["counts"]
                np.testing.assert_allclose(ticks,np.rint(v["life"]*10)+v["caught"]+v["starved"])
                self.assertFalse((lo+hi)[[0,3]].any())
                self.assertTrue(np.all(above<=ticks))
            with np.load(DEST/f"body{b}.npz") as f:
                self.assertEqual(f["trace"].shape,(120,4,128,8))
        summary = analyze(DEST)
        for k in ("points","eaten","caught","starved"):
            e = summary[k]["effects"]
            self.assertAlmostEqual(e["baseline"]["mean"]+e["response"]["mean"],e["D-A"]["mean"])
            self.assertAlmostEqual(e["interaction"]["mean"],e["D-C"]["mean"]-e["B-A"]["mean"])
