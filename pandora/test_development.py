"""Scripted replies test the machinery only. Real hive trials are separate."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from . import development as dev
from . import needs


def answers(variant="original", part="memory"):
    names, start, _ = dev.VARIANTS[variant]

    def reader(role, prompt, limit, **options):
        if role == dev.introspection.QUESTION:
            return json.dumps(
                {
                    "status": "gap",
                    "evidence": "mismatches",
                    "need": "Recognise quiet requests",
                    "question": "Why did the light go out?",
                    "test": "Check the quiet tick",
                }
            )
        if "flag ::=" in options["grammar"]:
            return json.dumps({n: [i == start] * 2 for i, n in enumerate(names)})
        return json.dumps({"part": part, "reason": "Distinguish different histories"})

    return reader


class Development(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_variants(self):
        for variant in dev.VARIANTS:
            if variant == "removed":
                continue
            with self.subTest(variant=variant):
                folder = self.root / variant
                record = dev.experiment(folder, variant, answers(variant))
                self.assertEqual(record["state"], "resolved")
                self.assertEqual(
                    record["installation"]["pending"], [True, True, False, False]
                )
                self.assertEqual(record["installation"]["bypass_mismatches"], 1)
                result = dev.artifacts.read(folder / "result.json")
                self.assertEqual(result["qualification"]["passed"], 64)
                self.assertEqual(len(result["rounds"][0]["trials"]), 14)
                with patch.object(dev.hive, "consult", side_effect=AssertionError):
                    self.assertEqual(dev.verify(folder), record)
                with needs.database(folder / "needs.sqlite3") as db:
                    self.assertEqual(needs.get(db, 1)["state"], "resolved")

    def test_exhaustion_and_restore(self):
        folder = self.root / "removed"
        record = dev.experiment(folder, "removed", answers("removed", "relation"))
        self.assertEqual(record["state"], "seeking help")
        self.assertEqual(dev.verify(folder), record)
        rounds = dev.artifacts.read(folder / "result.json")["rounds"]
        self.assertEqual(len(rounds), 3)
        self.assertIn("failure", rounds[0]["feedback"])
        with needs.database(folder / "needs.sqlite3") as db:
            self.assertIn("relation", needs.request_text(db, 1))
            restored = self.root / "restored"
            restored.mkdir()
            self.assertEqual(
                dev.execute(db, 1, restored, "restored", answers())["state"], "resolved"
            )

    def test_rejects_bad_predictions_and_malformed_replies(self):
        for i, reader in enumerate(
            [answers("reversed"), lambda *a: "nonsense", answers(part="flag")]
        ):
            folder = self.root / str(i)
            record = dev.experiment(folder, "original", reader)
            self.assertEqual(record["state"], "seeking help")
            self.assertFalse((folder / "genome.json").exists())
            self.assertEqual(dev.verify(folder), record)

    def test_tamper(self):
        folder = self.root / "trial"
        dev.experiment(folder, "original", answers())
        (folder / "genome.json").write_text("{}")
        with self.assertRaises(ValueError):
            dev.verify(folder)

    def test_cannot_close_unrelated_need(self):
        with needs.database(self.root / "db") as db:
            key = needs.remember(db, {"goal": "Something else", "operation": "other"})
            with self.assertRaises(ValueError):
                dev.execute(db, key, self.root, "original", answers())
            self.assertEqual(needs.get(db, key)["state"], "open")

    def test_change_during_development(self):
        folder = self.root / "trial"

        def interrupt(*args, **kwargs):
            with needs.database(folder / "needs.sqlite3") as db:
                needs.defer(db, 1)
            return answers()(*args, **kwargs)

        with self.assertRaisesRegex(ValueError, "changed"):
            dev.experiment(folder, "original", interrupt)
        with needs.database(folder / "needs.sqlite3") as db:
            self.assertEqual(needs.get(db, 1)["state"], "dormant")
            self.assertFalse(
                any(e["kind"] == "capability" for e in needs.history(db, 1))
            )

    def test_recorded_model_failure(self):
        folder = self.root / "trial"

        def unavailable(*a, **kw):
            raise RuntimeError("offline")

        dev.experiment(folder, "original", unavailable)
        self.assertIn("offline", dev.verify(folder)["request"])
        (folder / "call-1.json").write_text('{"role":"tampered","prompt":"","limit":0}')
        with self.assertRaises(ValueError):
            dev.verify(folder)

    def test_crossed_genome(self):
        folder = self.root / "trial"
        dev.experiment(folder, "original", answers())
        genome = dev.artifacts.read(folder / "genome.json")
        body = {
            "inputs": {"amber": "flag", "blue": "flag"},
            "outputs": {"pending": "flag"},
        }
        outcome = dev.qualify(genome, body, 1)
        self.assertEqual(outcome["passed"], 8)
        self.assertNotIn("artifact", outcome)
