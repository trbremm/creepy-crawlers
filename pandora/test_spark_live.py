"""Exercise the actual Spark worker without a Bluetooth connection."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from . import spark_live as live
from .partner_thump_memory import genes
from .seam_births import worker


class LiveSparkTest(TestCase):
    def test_stream_and_resume(self):
        card = genes.write("spark")
        with worker("partner_thump") as run:
            state = run(genes.grow(card), None, [])["state"]
        doc = dict(core="partner_thump", body="test", genome=card, parent=None, state=state)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            parent = root / "parent.json"
            expected = live.digest(doc)
            parent.write_text(json.dumps(dict(doc, checksum=expected)))
            with patch.object(live, "HOME", root), patch.object(live, "source", return_value=parent):
                for i in range(2):
                    folder = root / str(i)
                    folder.mkdir()
                    with live.volume("test", folder) as (call, _, checksum):
                        self.assertEqual(checksum, expected)
                        sample = dict(t=0, light=20, velocity=[0,0], ports=dict(
                            velocity=[0,0], accelerometer=[0,0,1], applied_roll=[0,0]))
                        result = call(dict(samples=[sample]))
                        self.assertIsNone(result["state"])
                        self.assertEqual(len(result["rows"][0]["forecast"]), 32)
                    saved = live.load(folder / "checkpoint.json")
                    self.assertEqual(saved, live.load(root / "yin-live.json"))
                    self.assertEqual(saved["parent"], expected)
                    self.assertEqual(saved["state"]["adaptive"]["sheet"]["ticks"], i+1)
                    expected = saved["checksum"]
                with self.assertRaises(ValueError):
                    live.initial("other")
