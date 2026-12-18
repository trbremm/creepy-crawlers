"""Private storage is never used. All choices here are invented."""
import json
from pathlib import Path
import tempfile
import unittest

from . import ACTIONS
from .frontiers import report
from .local import request
from .retention import Adaptive
from .tool_probe import report as menu_report

A, B, C, D = ACTIONS


class Retention(unittest.TestCase):
    def test_scattered_switch_restore_and_expire(self):
        for delay, expected in ((7, A), (8, B)):
            model = Adaptive()
            for item in (A, A, B, A):
                model.observe("x", item)
            self.assertEqual(model.predict("x", ACTIONS), A)
            for item in (B, B):
                model.observe("x", item)
            self.assertEqual(model.predict("x", ACTIONS), B)
            self.assertEqual(model.explain("x", ACTIONS)["dormant"], A)
            for _ in range(100):
                model.observe("y", C)
                model.observe("x", D, (C, D))
            self.assertEqual(model.explain("x", ACTIONS)["remaining"], 8)
            for _ in range(delay):
                model.observe("x", B)
            model.observe("x", A)
            self.assertEqual(model.predict("x", ACTIONS[::-1]), expected)

    def test_period_missing_twice(self):
        model = Adaptive()
        for i in range(1, 31):
            if i in (25, 30):
                self.assertEqual(model.predict("x", ACTIONS), B)
            model.observe("x", B if i <= 20 and i % 5 == 0 else A)
        self.assertIsNone(model.explain("x", ACTIONS)["interval"])

    def test_privacy_controls_and_restart(self):
        import subprocess
        import sys
        with tempfile.TemporaryDirectory() as home:
            path = Path(home)/"fixture.db"
            request(path, "enable")
            for i, choice in enumerate((A, A, B, B, A)):
                request(path, "adaptive", f"n{i}", "c1")
                request(path, "choose", f"n{i}", choice)
            restored = subprocess.check_output(
                [sys.executable, "-B", "-S", "-c",
                 "import sys; from pathlib import Path; from thiago.local import request; "
                 "print(request(Path(sys.argv[1]),'adaptive','n6','c1')['suggestion'])",
                 str(path)], cwd=Path(__file__).resolve().parents[1], timeout=15)
            self.assertEqual(restored.strip(), A.encode())
            request(path, "correct", "n4", B)
            self.assertEqual(request(path, "adaptive", "n7", "c1")["suggestion"], B)
            request(path, "forget", "n1")
            self.assertIsNone(request(path, "adaptive", "n8", "c1")["dormant"])
            request(path, "disable")
            with self.assertRaises(ValueError):
                request(path, "adaptive", "n9", "c1")
            request(path, "erase", "ALL")
            self.assertEqual(request(path, "inspect")["events"], [])

    def test_deterministic_trials(self):
        results = report()
        self.assertEqual(results, json.loads(Path(__file__).with_name("retention.json").read_bytes()))
        for rows in results["scores"].values():
            for row in rows.values():
                self.assertEqual(row["correct"]+row["wrong"], row["answered"])
                self.assertEqual(row["answered"]+row["abstained"], row["total"])
        for row in results["kit"]:
            self.assertTrue(row["menu_invariant"])
            self.assertEqual(row["cut"]["answered"], 0)

    def test_pandora(self):
        trials = menu_report()
        self.assertEqual(trials, json.loads(Path(__file__).with_name("menus.json").read_bytes()))
        self.assertEqual(trials["same"]["firstTwo"][0]["shared"], A)
        self.assertEqual(trials["changed"]["firstTwo"][0]["shared"], A)
        self.assertIsNone(trials["missing"]["firstTwo"][0]["shared"])
