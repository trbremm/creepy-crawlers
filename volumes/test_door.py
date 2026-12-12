"""Run from the root with python -m unittest volumes.test_door."""
import json
from pathlib import Path
import tempfile
import unittest

from volumes import door as D


class DoorTests(unittest.TestCase):
    def test_density_record(self):
        self.assertEqual(D.density_record({}), ("none", None))
        self.assertEqual(D.density_record({"bar_density": "x", "density_test": "y"}), ("legacy", None))
        state, passed = D.density_record({"density": {"tested": {"0.5": False, "1": True, "3": True}}})
        self.assertEqual((state, passed), ("recorded", [1.0, 3.0]))
        gap = {"density": {"verdict": "gap", "tested": {"0.5": None, "1": True, "2": None, "3": None}}}
        self.assertEqual(D.density_record(gap), ("none", None))

    def test_report_shape(self):
        rows = D.report()
        self.assertTrue(rows)
        self.assertTrue(all(r["status"] == "ready" for r in rows))
        self.assertTrue(all(set(r["checks"]) == set(D.CONDITIONS) for r in rows))
        self.assertIn("relay_avg_s3", D.exported_ids())

    def test_board_warnings(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            meta = dict(ready=True, rule="averaged links", density={"tested": {"1": True, "2": True}})
            (folder/"p.json").write_text(json.dumps(meta))
            ok = dict(part=dict(kernel="strip", id="p", density=2))
            self.assertEqual(D.board_warnings(ok, folder), [])
            half = dict(part=dict(kernel="strip", id="p", density=0.5))
            self.assertEqual(len(D.board_warnings(half, folder)), 1)
        self.assertTrue(D.board_warnings(dict(part=dict(kernel="fly_field_adder", seed=1, density=1))))

    def test_board_report(self):
        report = D.board_report()
        self.assertIn("relay.json", report)
        self.assertEqual(report["relay.json"], [])

    def test_strict_exit(self):
        self.assertEqual(D.main(["--json"]), 0)


if __name__ == "__main__":
    unittest.main()
