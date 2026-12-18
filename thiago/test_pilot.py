"""Synthetic fixtures only. Never resolve a real profile."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from . import ACTIONS, Companion
from .bench import report
from .local import request


class Pilot(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/"test.sqlite3"

    def ask(self, line):
        return request(self.path, *line.split())

    def train(self):
        self.ask("enable")
        for i in [1, 2]:
            self.assertIsNone(self.ask(f"forecast n{i} c1")["suggestion"])
            self.ask(f"choose n{i} explore")

    def test_control(self):
        self.assertEqual(self.ask("inspect"), dict(enabled=False, events=[]))
        with self.assertRaises(ValueError):
            self.ask("forecast n1 c1")
        self.assertFalse(self.path.exists())
        self.train()
        self.ask("forecast n3 c1")
        self.ask("disable")
        for invalid in ("forecast n4 c1", "choose n3 explore", "correct n1 challenge"):
            with self.assertRaises(ValueError):
                self.ask(invalid)
        self.ask("enable")
        with self.assertRaises(ValueError):
            self.ask("choose n3 explore")
        self.ask("disable")
        self.ask("forget n1")
        self.assertEqual(len(self.ask("inspect")["events"]), 1)
        with self.assertRaises(ValueError):
            self.ask("erase")
        self.ask("erase ALL")
        self.assertEqual(self.ask("inspect"), dict(enabled=False, events=[]))

    def test_order_and_bad_inputs(self):
        self.ask("enable")
        for invalid in ("choose n1 explore", "forecast n1 c1 explore explore",
                        "forecast n1 c1 challenge", "forecast n1 c1 explore invalid",
                        "forecast n1 text", "forecast secret c1"):
            with self.assertRaises(ValueError):
                self.ask(invalid)
        self.ask("forecast n1 c1 explore challenge")
        for invalid in ("forecast n1 c1", "correct n1 explore", "choose n1 demonstrate"):
            with self.assertRaises(ValueError):
                self.ask(invalid)
        self.ask("choose n1 challenge")
        with self.assertRaises(ValueError):
            self.ask("choose n1 challenge")
        row, = self.ask("inspect")["events"]
        self.assertEqual(row["forecast"]["sample"], 0)

    def test_correction_and_forget(self):
        self.train()
        p = self.ask("forecast n3 c1")
        self.assertEqual(p["suggestion"], "explore")
        self.assertIn(p["alternative"], set(ACTIONS)-{"explore"})
        self.ask("choose n3 challenge")
        self.ask("correct n2 challenge")
        self.assertEqual(self.ask("forecast n4 c1")["suggestion"], "challenge")
        self.ask("forget n3")
        self.assertIsNone(self.ask("forecast n5 c1")["suggestion"])
        rows = self.ask("inspect")["events"]
        self.assertEqual([r["id"] for r in rows], ["n1","n2","n5"])
        self.assertIsNone(rows[1]["forecast"])
        self.assertEqual(self.ask("forecast n6 c2")["sample"], 0)

    def test_restart_and_isolation(self):
        self.train()
        child = """import sys
from pathlib import Path
from thiago.local import request
print(request(Path(sys.argv[1]), "forecast", "n3", "c1")["suggestion"])"""
        out = subprocess.check_output([sys.executable, "-B", "-S", "-c", child, str(self.path)],
                                      cwd=Path(__file__).resolve().parents[1], timeout=15)
        self.assertEqual(out.strip(), b"explore")
        self.assertEqual(len(self.ask("inspect")["events"]), 3)
        self.assertEqual(request(self.path.with_name("another"), "inspect")["events"], [])
        with self.assertRaises(ValueError):
            request(Path(__file__).resolve().parent/"never.db", "enable")

    def test_terminal(self):
        from unittest.mock import patch
        from io import StringIO
        from . import __main__ as cli

        class Terminal(StringIO):
            def isatty(self):
                return True

        script = "enable\nforecast n1 c1\nchoose n1 explore\ninspect\nerase ALL\nquit\n"
        with (patch.object(cli, "local_path", return_value=self.path),
              patch.object(sys, "argv", ["thiago"]),
              patch.object(sys, "stdin", Terminal(script)),
              patch.object(sys, "stdout", Terminal()) as output):
            self.assertEqual(cli.main(), 0)
            self.assertIn('"choice": "explore"', output.getvalue())
        self.assertEqual(self.ask("inspect"), dict(enabled=False, events=[]))

    def test_window(self):
        model = Companion()
        for choice in ["challenge"]*10 + ["consolidate"]*5:
            model.observe("c1", choice)
        self.assertEqual(model.predict("c1", ACTIONS), "consolidate")
        self.assertIsNone(model.predict("c1", ["explore", "challenge"]))

    def test_replay(self):
        data = report()
        self.assertEqual(data, json.loads(Path(__file__).with_name("synthetic.json").read_bytes()))
        for row in data["kit"]:
            self.assertTrue(row["menu_invariant"] and row["intact"]["abstained_on_new"])
            self.assertEqual(row["intact"], row["relabeled"])
            self.assertEqual(row["cut"]["answered"], 0)
            self.assertEqual(row["rotated"]["correct"], 0)
