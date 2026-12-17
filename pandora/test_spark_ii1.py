"""Spark II.1 controls and private-lineage tests with synthetic packets."""
from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import patch

from . import spark_ii1_live as live
from .seam_births import worker
from .spark_ii1 import gene, save, load, digest
from .test_spark_ii import packet


class Alignment(TestCase):
    def test_parent_and_cut(self):
        card = gene.write()
        board = gene.grow(card)
        card["alignment"]["noise"] = 0
        with self.assertRaises(ValueError):
            gene.grow(card)
        samples = [packet(i) for i in range(25)]
        samples[6]["light"] = 725
        samples[15]["velocity"] = samples[15]["ports"]["velocity"] = [.12, 0]
        with worker("spark_ii") as call:
            old = call(gene.spark_ii.grow(card["parent"]), None, samples)
        with worker("spark_ii1") as call:
            muted = call(board, None, samples, fixedEye=True, noAnchor=True, noBody=True)
            for x in muted["rows"]:
                for k in ("eye", "shift", "external"):
                    x["inquiry"].pop(k)
            self.assertEqual(old["rows"], muted["rows"])
            frozen = call(board, None, samples, noWrite=True)
            self.assertFalse(frozen["state"]["alignment"]["pending"])
            self.assertFalse(frozen["state"]["inquiry"]["sites"])
            first = call(board, None, samples[:15])
            tail = call(board, first["state"], samples[15:])
            full = call(board, None, samples)
            self.assertGreater(tail["rows"][0]["inquiry"]["external"], .5)
            self.assertEqual(tail["state"], full["state"])
            self.assertEqual(tail["rows"], full["rows"][15:])

    def test_private_stage(self):
        card = gene.spark_ii.write()
        with worker("spark_ii") as call:
            state = call(gene.spark_ii.grow(card), None, [packet(0)])["state"]
        with tempfile.TemporaryDirectory() as tmp, patch.object(live.parent, "HOME", Path(tmp)), \
                patch.object(live, "HOME", Path(tmp)/"child"):
            path = Path(tmp)/"yin-live.json"
            doc = dict(core="spark_ii", genome=card, body="test", state=state, parent=None)
            save(path,dict(doc,checksum=digest(doc)))
            original = path.read_bytes()
            live.stage()
            self.assertRaises(ValueError, live.initial, "other")
            for i in range(2):
                run = live.HOME/str(i)
                run.mkdir()
                with live.volume("test", run) as (call, _, checksum):
                    reply = call(dict(samples=[packet(0)]))
                    self.assertIsNone(reply["state"])
                    self.assertIn("external", reply["rows"][0]["inquiry"])
                saved = load(run/"checkpoint.json")
                self.assertEqual(saved,load(live.HOME/"yin-live.json"))
                self.assertEqual(saved["parent"], checksum)
                self.assertEqual(saved["state"]["adaptive"]["sheet"]["ticks"], i+2)
            self.assertEqual(path.read_bytes(),original)
