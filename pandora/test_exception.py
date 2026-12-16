"""Interventions on the active tag, before and after pruning."""
import json
import unittest
import copy
import numpy as np
from mendel.exception import grow
from .exception import ROOT, start, terrain, test as probe, encounter, tick


class ExceptionTests(unittest.TestCase):
    def setUp(self):
        self.folder = ROOT/"frankenbolt-exception/result"
        self.card = json.loads((self.folder/"genome.json").read_bytes())
        self.board = grow(self.card)
        self.env = terrain(5209)
        self.good = int(self.env[0][0][0][1].argmin())

    def test_closed_genome(self):
        for key in ("lifetime","confidence","turn"):
            with self.assertRaises(ValueError):
                grow(dict(self.card, **{key: -1}))

    def test_shock_is_required(self):
        b, body = start(self.board, 5209, self.folder, "local")
        encounter(b, self.env, body, self.good, -.1)
        self.assertFalse(b.tissue.ttl.any())
        self.assertFalse(b.tissue.shield.any())

    def test_tag_alignment(self):
        b, body = start(self.board, 5209, self.folder, "local")
        body, _ = encounter(b, self.env, body, self.good, 1.65)
        t = b.tissue
        selected = t.address[t.ttl>0].copy()
        self.assertEqual(len(selected), 1)
        for i in range(80,160):
            body,_ = tick(b, self.env, body, i)
        for i in range(160,192):
            body,_ = tick(b, self.env, body, i, "both")
        np.testing.assert_array_equal(selected,t.address[t.ttl>0])
        np.testing.assert_array_equal(t.ttl,t.shield)
        self.assertEqual(t.ttl.max(),16)
        for i in range(192,208):
            body,_ = tick(b, self.env, body, i, "rest")
        self.assertFalse(t.ttl.any())
        self.assertFalse(t.shield.any())
        np.testing.assert_array_equal(t.effective(),t.credit)

    def test_confidence_changes_readout_only(self):
        b, body = start(self.board, 5209, self.folder, "local")
        encounter(b, self.env, body, self.good, 1.65)
        twin = copy.deepcopy(b)
        twin.tissue.mode = "uniform"
        a, c = [probe(x,self.env,self.good) for x in (b,twin)]
        self.assertNotEqual(a["new_request"], c["new_request"])
        for attr in ("rest","address","credit","ttl","shield"):
            np.testing.assert_array_equal(getattr(b.tissue,attr),getattr(twin.tissue,attr))
        self.assertEqual(b.rng.bit_generator.state,twin.rng.bit_generator.state)
