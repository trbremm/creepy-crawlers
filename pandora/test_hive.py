import json
from pathlib import Path
import tempfile
import unittest
from .catalog import reply
from .creature import REFERENCES, target

from .catalog import catalog
from .hive import run, selection


class HiveTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = catalog()

    def test_decisions(self):
        for malformed in ("", "travel or explore", "travel; print(1)", "skip"):
            with self.assertRaises(ValueError):
                selection(malformed, {"travel", "explore"})
        self.assertEqual(selection("**Key**: travel\nmore", {"travel"}), "travel")

    def test_ordinary_operation(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"one"
            with self.assertRaises(ValueError):
                run(self.entries, "log", "inspect", out, True)
            run(self.entries, "log", "inspect", out, ask=lambda *_: "advice")
            self.assertFalse((out/"evidence.json").exists())
            self.assertIn("advice", (out/"review.json").read_text())
            with self.assertRaises(FileExistsError):
                run(self.entries, "log", "inspect", out)


    def test_toddler_regression(self):
        for goal in ("Use Pandora to grow a walking humanoid", "Make a better toddler"):
            op = target(goal)
            self.assertEqual(op, "biped/toddler_genome.py")
            if op in self.entries:
                answer, choices = reply(self.entries, goal)
                self.assertIn("pandora grow", answer)
                self.assertEqual(choices, [op])
        with self.assertRaises(ValueError):
            target("Grow a walking spider")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"run"
            for old in REFERENCES:
                if old in self.entries:
                    with self.assertRaisesRegex(ValueError, "Reference only"):
                        run(self.entries, old, "walk", out, True)
            if op in self.entries:
                with self.assertRaisesRegex(ValueError, "local hive"):
                    run(self.entries, op, "walk", out, True, lambda *_: "motion")
            self.assertFalse(out.exists())

    def test_different_goal_cannot_inherit_receipt(self):
        from .test_pandora import invoke
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp)/"request.json").write_text(json.dumps({"request": "Grow a toddler"}))
            result = invoke("verify", tmp, "--goal", "Teach it to walk")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"different goal", result.stderr)
