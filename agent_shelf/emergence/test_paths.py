"""Run from the root with python -m unittest agent_shelf.emergence.test_paths."""
import unittest
import json

from .bridges import cover, endpoints, tanh_approx
from .cycles import verify
from .paths import HERE, models, margins
from .assay import records
from .path_plot import draw
from .test_reversal import runner
import numpy as np
import torch


def read(key):
    return json.loads((HERE/(key+".json")).read_text())


class PathChecks(unittest.TestCase):
    def test_squash(self):
        x = np.linspace(-16,16,50001)
        self.assertLess(float(np.max(abs(tanh_approx(x)-np.tanh(x)))),1.e-10)

    def test_short_paths(self):
        for seed,net in models():
            for fit in read("stages")[str(seed)]:
                nodes = torch.tensor(fit[0]["nodes"])
                # float32 endpoints move ~4e-7 between torch builds (LESSONS L38)
                self.assertTrue(torch.allclose(nodes[[0,-1]],endpoints(net)["00"],rtol=0,atol=1e-5))
                for i in range(len(nodes)-1):
                    result = cover(net,nodes[i:i+2],1)
                    self.assertEqual(result["unresolved"],0)
                    self.assertGreater(result["floor"],0)
            for box in verify(net)["boxes"]:
                self.assertLess(box["contraction"],1.)

    def test_chords(self):
        torch.set_num_threads(1)
        for seed,tag,net in records():
            if tag!="staged":
                continue
            for key,points in endpoints(net.requires_grad_(False)).items():
                row = read("bridges")[str(seed)][key]
                if row["bad"]:
                    t = torch.linspace(0.,1.,257)[:,None]
                    self.assertLess(margins(net,torch.lerp(*points,t)).min(),0)
                else:
                    cert = cover(net,points)
                    self.assertEqual(cert["unresolved"],0)
                    self.assertGreater(cert["floor"],0)
                if key in ("10","21"):
                    self.assertEqual(row["bad"],0)

    def test_scalar_phase(self):
        for model in read("long"):
            if model["tag"]!="staged" or model["seed"] not in (442,446):
                continue
            end = runner(model)
            a,b = [end(bits+[0]*128)[0] for bits in ([0,0,1],[0,1,0])]
            self.assertGreater(np.linalg.norm(np.subtract(a,b)),6)
            np.testing.assert_allclose(end([0],a)[0],b,atol=1.e-8)
            np.testing.assert_allclose(end([0],b)[0],a,atol=1.e-8)

    def test_long_counts(self):
        data = read("path_long")
        for seed,row in data.items():
            for k,v in row.items():
                self.assertEqual(sum(v["first_error"])+sum(v["all_steps"]),65*4096)
                if seed in ("442","446") and k in ("10","01"):
                    self.assertEqual(min(v["all_steps"]),4096)
        self.assertEqual(draw(data),(HERE/"paths.svg").read_text(encoding="utf-8"))
