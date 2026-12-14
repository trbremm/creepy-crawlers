"""Run from decide using python -B -m unittest test_caution."""
import unittest
import json
import numpy as np
import torch
from adaptive_caution import DEST, TEST, SEEDS, frozen, policy
from fear_headroom import ROOT, WORLDS, verify, transfer
from caution_scores import adaptive, control


class CautionChecks(unittest.TestCase):
    def test_headroom(self):
        verify()
        x,b,t = np.meshgrid(*([np.linspace(0,1,17)]*3))
        y = transfer(x,b,t)
        self.assertTrue(((0<=y)&(y<=1)).all())
        np.testing.assert_allclose(transfer(x,b,b),x,atol=1e-14)
        np.testing.assert_array_equal(transfer(b,b,t),t)
        cuts = np.array(control(ROOT)["counts"])
        self.assertEqual(int(cuts[1:].take([0,2,3],axis=1)[:2].sum()),0)
        self.assertGreater(cuts[2,1],0)

    def test_paired_results(self):
        d = json.loads((DEST/"scores.json").read_text())
        self.assertEqual(d["sha256"],json.loads((ROOT/"scores.json").read_text())["sha256"])
        pairs = np.loadtxt(DEST/"pairs.csv",delimiter=",")
        self.assertFalse((set(TEST)|set(WORLDS)) & set(pairs[:,2]))
        self.assertFalse(set(TEST)&set(WORLDS))
        valid = pairs[pairs[:,3]==1,4:6]
        mu,sd,nets = frozen(DEST)
        np.testing.assert_allclose(valid.mean(0),mu)
        np.testing.assert_allclose(valid.std(0).clip(.01),sd)
        for board in (1,2):
            rows = {k:np.array(v) for k,v in d["boards"][str(board)].items()}
            np.testing.assert_array_equal(rows["points"],rows["eaten"]-5*(rows["caught"]+rows["starved"]))
            x = np.load(DEST/f"body{board}.npz")["changes"]
            self.assertEqual(x.shape,(5,9,64,3))
            self.assertEqual(np.ptp(x[0,:,:,:2],axis=0).max(),0.)
            for j,net in enumerate(nets):
                inputs = x[:,j+3,:,:2].reshape(-1,2)
                np.testing.assert_allclose(policy(net,inputs,mu,sd),x[:,j+3,:,2].ravel(),atol=2e-6)
                np.testing.assert_allclose(x[:,j+6,:,2],policy(net,mu[None],mu,sd)[0],atol=2e-6)
                self.assertGreater(np.ptp(x[:,j+3,:,2]),.001)
        summary = adaptive(DEST)
        self.assertEqual(sum(summary["training_low_tie_high"]),len(valid))

    def test_counterfactual(self):
        data = json.loads((DEST/"probe.json").read_text())
        command = np.array(data["commands"])
        for j in range(3):
            self.assertGreater(np.ptp(command[j+3,:,0]),.001)
            self.assertLess(np.ptp(command[j+6,:,0]),1e-6)
        self.assertLess(np.ptp(command[:,:,1]),1e-6)
