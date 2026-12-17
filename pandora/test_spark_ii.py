import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from . import spark_ii_live as live
from .seam_births import worker
from .spark_ii import gene, digest, load


def packet(i):
    return dict(t=i*.1, light=25+i%2, velocity=[0,0],
                ports=dict(velocity=[0,0], applied_roll=[.02,0], accelerometer=[0,0,1]))


class SparkII(TestCase):
    def test_isolation(self):
        card = gene.write()
        board = gene.grow(card)
        card["inquiry"]["directions"] = 2
        with self.assertRaises(ValueError):
            gene.grow(card)
        samples = [packet(i) for i in range(16)]
        with worker("spark_adaptive") as call:
            old = call(gene.spark_episodic.spark_adaptive.grow(card["parent"]["parent"]), None, samples)
        with worker("spark_ii") as call:
            neutral = call(board, None, samples, bypass=True)
            for x in neutral["rows"]:
                x.pop("inquiry")
            self.assertEqual(old["rows"], neutral["rows"])
            frozen = call(board, None, samples, noWrite=True)
            self.assertFalse(frozen["state"]["inquiry"]["sites"])
            learned = call(board, None, samples)
            self.assertTrue(learned["state"]["inquiry"]["sites"])
            self.assertTrue(any(r["inquiry"]["pressure"] > 0 for r in learned["rows"]))
            resumed = call(board, learned["state"], [packet(16)])
            whole = call(board, None, samples+[packet(16)])
            self.assertEqual(resumed["state"], whole["state"])
            self.assertEqual(resumed["rows"][0], whole["rows"][-1])
        self.assertEqual(old["attempts"], 0)

    def test_stream(self):
        card = gene.write()
        with worker("spark_ii") as call:
            state = call(gene.grow(card), None, [])["state"]
        doc = dict(core="spark_ii", genome=card, parent=None, state=state, body="test")
        with TemporaryDirectory() as tmp, patch.object(live, "HOME", Path(tmp)):
            parent = digest(doc)
            (live.HOME/"seed.json").write_text(json.dumps(dict(doc,checksum=parent)))
            for i in range(2):
                run = live.HOME/str(i)
                run.mkdir()
                with live.volume("test", run) as (call, _, checksum):
                    self.assertEqual(parent, checksum)
                    row = call(dict(samples=[packet(0)]))
                    self.assertIsNone(row["state"])
                    self.assertIn("inquiry", row["rows"][0])
                saved = load(run/"checkpoint.json")
                self.assertEqual(saved,load(live.HOME/"yin-live.json"))
                self.assertEqual(saved["state"]["adaptive"]["sheet"]["ticks"], i+1)
                parent = saved["checksum"]
            with self.assertRaises(ValueError):
                live.initial("other")
