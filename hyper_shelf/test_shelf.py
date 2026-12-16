import json
import unittest
from hashlib import sha256
import numpy as np
import torch

from volumes.shelves import inventory, ROOT
from . import load, HERE
from .material import Material
from .chain import Chain
from library.port import Strip


class Tests(unittest.TestCase):
    def test_inventory(self):
        rows = json.loads((HERE/"index.json").read_bytes())["parts"]
        original = {r["id"]:r for r in inventory()["parts"]}
        self.assertEqual(rows.keys(), original.keys())
        self.assertEqual(rows.keys(), json.loads((HERE/"probes.json").read_bytes()).keys())
        for name,r in rows.items():
            src = original[name]
            self.assertEqual(src["status"],r["source_status"])
            self.assertEqual(sha256((ROOT/src["weights"]).read_bytes()).hexdigest(),r["sha256"])

    def test_material(self):
        xyz = np.array([[0,0,0],[.7,0,0]])
        m = Material(xyz)
        m.advance([0,0],.1)
        self.assertFalse(m.bend.any())
        m.advance([1,0],.02)
        self.assertFalse(m.rest.any())
        m.advance([1,0],.38)
        self.assertGreater(m.bend[1],0)
        self.assertEqual(m.rest[1],0)
        saved = m.save()
        m.advance([0,0],1)
        np.testing.assert_array_equal(m.rest, saved["rest"])
        other = Material(xyz[:,::-1]+4)
        other.advance([1,0],.4)
        np.testing.assert_allclose(other.bend,saved["bend"])
        other.advance([-1,0],.8)
        self.assertLess(other.rest[0],0)
        for x,t in [([1],.1),([np.nan,0],.1),([2,0],.1),([1,0],.015)]:
            with self.assertRaises(ValueError):
                m.advance(x,t)

    def test_bound_restart(self):
        p = load("wave_body_avg_s2")
        p.material.advance(np.ones(16),.2)
        saved = p.save()
        with self.assertRaises(ValueError):
            load("wave_body_avg_s1").restore(saved)
        with self.assertRaises(ValueError):
            load("wave_body_avg_s2",gain=.005).restore(saved)
        saved["material"]["waves"][0][0] = np.inf
        with self.assertRaises(ValueError):
            p.restore(saved)

    def test_live(self):
        torch.set_num_threads(1)
        c = Chain("wave_body_avg_s2",2)
        p = c.parts[0].source
        plain = Strip([None,p,p])
        h = plain.zeros(1)
        for _ in range(20):
            h, out = plain.step(h,torch.tensor([[[1.,0.]]]))
            np.testing.assert_array_equal(c.step([1,0],bypass=True),out[0,1:].numpy())
        saved = json.loads(json.dumps(c.save()))
        expected = c.step([0,1])
        c.restore(saved)
        np.testing.assert_array_equal(c.step([0,1]),expected)
        c.restore(saved)
        self.assertFalse(np.array_equal(c.step([0,1],bypass=True),expected))
