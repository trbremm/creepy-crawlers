"""Run from decide with python -B -m unittest test_attention_gates."""
import unittest
import numpy as np
import torch
import attention_eval as E
from attention_gates import volume_seq, strips, SEEDS, KINDS


class GateChecks(unittest.TestCase):
    def test_matched_initialization(self):
        for seed in SEEDS:
            a,b = [E.make(k,seed) for k in KINDS[2:]]
            self.assertTrue(all(torch.equal(p,q) for p,q in zip(a.parameters(),b.parameters())))
            self.assertEqual(a.bias.abs().sum(),0)
            self.assertTrue(b.bias[0,1]<0)
            self.assertEqual([sum(p.numel() for p in E.make(k,seed).parameters()) for k in KINDS],
                             [146,142,146,146])

    @torch.no_grad()
    def test_training_serving_alignment(self):
        x = torch.rand(3,14,4,generator=torch.Generator().manual_seed(17))
        for (k,seed),net in E.models().items():
            for m in E.DENSITIES:
                live = E.replay(k,net,x.numpy(),m,1801)
                if k in ("shelf","volume"):
                    reference = volume_seq(strips(net,m,1801),x)[:,1:]
                else:
                    reference = net(x[:,:-1].reshape(-1,4)).reshape(3,-1,2)
                np.testing.assert_allclose(live[:,1:],reference.numpy(),atol=2e-6)
            # Changing the current input cannot affect the current output.
            change = x.clone()
            change[:,6:,2] += .8
            first = E.replay(k,net,x.numpy(),1,1801)
            second = E.replay(k,net,change.numpy(),1,1801)
            np.testing.assert_array_equal(first[:,:7],second[:,:7])
            self.assertGreater(np.max(abs(first[:,7:]-second[:,7:])),1.e-6)

    @torch.no_grad()
    def test_board_uses_frozen_gates(self):
        from unittest.mock import patch
        bank = E.models()
        board = E.Board(bank,1)
        with patch.object(E.CH,"teacher",side_effect=AssertionError("teacher used in live test")):
            E.WD.run(board,E.WORLDS*len(bank),secs=.8)
        self.assertTrue(all(g.calls==8 for g in board.sel[0].gates))
        np.testing.assert_array_equal(board.first[0],np.zeros((len(bank),2)))
        self.assertGreater(np.ptp(board.first[2]),0)

    def test_scores(self):
        import json
        data = json.loads((E.OUT/"evaluation.json").read_text())
        self.assertEqual(len(data["bench"]),15)
        self.assertEqual(len(data["live"]),30)
        for r in data["live"]:
            v = r["values"]
            np.testing.assert_equal(np.array(v["points"]),np.array(v["eaten"])-5*(
                np.array(v["caught"])+np.array(v["starved"])))
            self.assertEqual(len(v["points"]),32)
            self.assertEqual(r["calls"],1200)
