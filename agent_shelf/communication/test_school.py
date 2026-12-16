import argparse
import hashlib
import json
import random
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

from agent_shelf.compose import ROOT, compose

from .cases import generate, replay, task
from .experiments import marks, mutate, qualifies, score, variants
from .live import chat_prompt, trial
from .protocol import languages, transmit
from .runner import execute, read, verify


class Communication(unittest.TestCase):
    def test_paired_school_and_restart(self):
        @contextmanager
        def fake_server(out):
            with (out / "calls.jsonl").open("x") as log:

                def call(system, text, limit=48, grammar=None):
                    params = {
                        "prompt": chat_prompt(system, text),
                        "grammar": grammar,
                        "n_predict": limit,
                        "index": log.tell(),
                    }
                    key = hashlib.sha256(json.dumps(params).encode()).hexdigest()
                    result = {
                        "params": params,
                        "key": key,
                        "answer": "UNKNOWN NO UNKNOWN UNKNOWN",
                        "inputs": 1,
                        "outputs": 4,
                        "model": "fixture",
                    }
                    print(json.dumps(result), file=log)
                    return result

                yield call

        with (
            tempfile.TemporaryDirectory() as folder,
            patch("agent_shelf.communication.school.session", fake_server),
        ):
            out = Path(folder) / "school"
            args = argparse.Namespace(
                command="school", out=out, limit=1, reference=False, budget=512
            )
            report = execute(args)
            self.assertEqual(report, verify(out))
            self.assertEqual(report["records"], 90)
            self.assertEqual(report["groups"]["transfer/all/C+"]["recoveries"], 3)
            self.assertEqual(len(read(out / "paired.json")), 15)
            self.assertEqual(len(read(out / "experiment.json")["board_cards"]), 8)

    def test_archive(self):
        rows = replay()
        self.assertEqual(len(rows), 18)
        for key, n in [("summary", 0), ("inline", 2), ("link", 2)]:
            self.assertEqual(sum(r["correct"] for k, r in rows.items() if k.startswith(key)), n)

    def test_board(self):
        text = compose((ROOT / "communication.board").read_text())
        self.assertIn("abstain", text)
        self.assertIn("source", text)

    def test_splits(self):
        dev, val, exam = [list(generate(s)) for s in ("dev", "validation", "transfer")]
        self.assertEqual(list(map(len, (dev, val, exam))), [72, 36, 72])
        self.assertEqual(len({r["id"] for r in dev + val + exam}), 180)
        self.assertFalse({r["subject"] for r in dev + val} & {r["subject"] for r in exam})
        self.assertEqual(sum(task(c)[1][3] == "UNKNOWN" for c in exam), 36)
        for name, c in variants(dev[0]):
            self.assertEqual(task(c)[1] == task(dev[0])[1], name not in ("missing", "swap"))

    def test_late_question(self):
        calls = []

        def ask(system, text, *args):
            calls.append((system, text))
            return {"key": "k", "inputs": 1, "outputs": 1, "answer": "hidden"}

        c = next(generate("dev"))
        row = trial(c, "D", ask)
        self.assertEqual(len(calls), 3)
        self.assertNotIn(row["questions"][0], calls[0][1])
        self.assertNotIn("hidden", calls[1][1])
        self.assertNotIn(str(c["values"][0]), calls[2][1])
        self.assertEqual(row["tokens"], 6)
        self.assertEqual(marks(row), [0] * 4)

    def test_selective_recovery(self):
        c = next(generate("dev"))
        row = transmit(c, "000001")
        self.assertEqual(row["request"], "after")
        self.assertEqual(row["initial"][2], "UNKNOWN")
        self.assertTrue(all(marks(row)))
        self.assertEqual(score([row])["recovery_net"], 2)
        complete = transmit(c, "101001")
        self.assertIsNone(complete["request"])
        self.assertTrue(all(marks(complete)))
        missing = dict(c, values=[None, 10, 20])
        self.assertEqual(transmit(missing, "101001")["answers"][0], "UNKNOWN")

    def test_shift(self):
        result = languages(list(generate("transfer", 2)))
        self.assertGreater(result["relative"]["collisions"], 0)
        self.assertEqual(result["literal"]["collisions"], 0)
        for stats in result.values():
            self.assertEqual(stats["total"], stats["translated"])
            self.assertEqual(stats["total"], stats["recovered"])

    def test_cost_gate(self):
        rows = [transmit(c, "101000") for c in generate("transfer", 2)]
        self.assertFalse(qualifies(rows, rows))
        self.assertTrue(qualifies(rows, [dict(r, tokens=10) for r in rows]))
        bad = [dict(r, answers=[]) if r["case"]["family"] == "timing" else r for r in rows]
        self.assertFalse(qualifies(bad, [dict(r, tokens=10) for r in rows]))
        self.assertEqual(mutate("000000", random.Random(11))[0].count("1"), 1)

    def test_offline_runs(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in ("probe", "adapt", "cycle", "evolve"):
                out = Path(folder) / name
                args = argparse.Namespace(
                    command=name, out=out, limit=2, reference=True, budget=512
                )
                report = execute(args)
                self.assertEqual(verify(out), report)
                self.assertEqual(report["actual_calls"], 0)
                data = read(out / "experiment.json")
                if name == "adapt":
                    self.assertTrue(data["restored"])
                    self.assertEqual(data["restart_differences"], [])
                    self.assertFalse(any("transfer" in r["case"] for r in data["history"]))
                if name == "evolve":
                    self.assertFalse(data["eligible"])
                    self.assertEqual(len(data["searches"]), 3)
                    for search in data["searches"]:
                        self.assertEqual(len(search["ancestry"]), 48)
                        self.assertEqual(len(search["tests"]), 3)
                if name == "cycle":
                    self.assertEqual(len(data["decisions"]), 3)
                with self.assertRaises(FileExistsError):
                    execute(args)
                (out / "report.json").write_text("{}")
                with self.assertRaises(ValueError):
                    verify(out)
