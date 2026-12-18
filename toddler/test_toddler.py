import io
import json
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
import tempfile
import unittest

from toddler import answer, ask, demo
from toddler.__main__ import main


def panel():
    return {"target": "the reading", "cases": [
        {"when": {"port": port}, "predictions": dict(zip("abcd", values))}
        for port, values in [("near", "0010"), ("far", "0011"), ("side", "0100")]
    ]}


class TestToddler(unittest.TestCase):
    def test_genesis(self):
        p = demo()
        q = ask(p)
        self.assertEqual(q["probe"], {"start": "0", "direction": "anticlockwise"})
        self.assertEqual(q["predictions"], {"direction": "0", "start": "3"})
        for value, name in [("0", "direction"), ("3", "start")]:
            result = ask(answer(p, value))
            self.assertEqual(result["status"], "resolved")
            self.assertEqual(result["remaining"], [name])
            self.assertIsNone(result["question"])
        self.assertEqual(ask(answer(p, "9"))["status"], "contradiction")
        self.assertEqual(p, demo())

    def test_no_disagreement(self):
        p = demo()
        p["cases"][1]["answer"] = "3"
        self.assertEqual(ask(p)["status"], "indistinguishable")
        with self.assertRaises(ValueError):
            answer(p, "3")

    def test_probe_choice_depends_on_evidence(self):
        p = panel()
        self.assertEqual(ask(p)["probe"]["port"], "far")
        for value, next_port in [("0", "side"), ("1", "near")]:
            next_p = answer(p, value)
            self.assertEqual(ask(next_p)["probe"]["port"], next_port)
            self.assertEqual(ask(answer(next_p, "1"))["status"], "resolved")
        self.assertEqual(ask(answer(p, "2"))["remaining"], [])

    def test_incomplete_predictions(self):
        p = panel()
        del p["cases"][0]["predictions"]["b"]
        with self.assertRaises(ValueError):
            ask(p)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as folder:
            f = Path(folder) / "panel.json"
            f.write_text(json.dumps(panel()), encoding="utf-8")
            with redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main([str(f), "--answer", "0", "--answer", "1", "--json"]), 0)
            self.assertEqual(json.loads(out.getvalue())["remaining"], ["b"])
            f.write_text("{}", encoding="utf-8")
            with redirect_stderr(io.StringIO()):
                self.assertEqual(main([str(f)]), 2)
