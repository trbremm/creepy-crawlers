"""Synthetic gates and a public HighLife comparison. Never touch the live queue."""
from copy import deepcopy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from . import intake as gate


class Intake(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.git("init", "-q")
        self.study = dict(id="echo", title="Echo", question="Which pulse?",
                          parts=[], limits="One pulse", control="Remove the pulse")
        catalog = self.root / "docs/argiope/catalog.json"
        catalog.parent.mkdir(parents=True)
        catalog.write_text(json.dumps(dict(experiments=[dict(genome=self.study)])))
        self.git("add", ".")
        self.git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.org",
                 "commit", "-qm", "base", "--no-gpg-sign")
        self.title = "Echo timing"
        self.log = "log/2026-12-18/1200-echo.md"
        self.expected = gate.prepare(self.root, ("base", [self.study]), self.title)
        self.review = deepcopy(self.expected)
        self.review["responses"][0].update(decision="challenge",
            why="The pulse could persist beyond the reset",
            test="Delay sampling by three intervals after reset")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.root, check=True, stdout=subprocess.PIPE)

    def test_staged_manual_bypass(self):
        log = self.root / self.log
        log.parent.mkdir(parents=True)
        log.write_text("## 2026-12-18 12:00 — Echo timing\n", encoding="utf8")
        self.git("add", ".")
        gate.save(self.root, self.log, self.review)
        with self.assertRaisesRegex(ValueError, "immutable"):
            gate.check(self.root, "HEAD")
        self.git("add", ".")
        self.assertEqual(gate.check(self.root, "HEAD"), 1)
        log.write_text("## 2026-12-18 12:00 — Different\n", encoding="utf8")
        self.git("add", ".")
        with self.assertRaisesRegex(ValueError, "another effort"):
            gate.check(self.root, "HEAD")

    def test_repeated_start(self):
        gate.save(self.root, self.log, self.review)
        self.git("add", ".")
        self.git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.org",
                 "commit", "-qm", "receipt", "--no-gpg-sign")
        with self.assertRaisesRegex(ValueError, "fresh history"):
            gate.read_review(self.root, self.title, self.root / gate.receipt(self.log))

    def test_experiment_without_log(self):
        path = self.root / "experiments/echo.json"
        path.parent.mkdir()
        path.write_text(json.dumps(dict(sources=[self.log])))
        self.git("add", ".")
        with self.assertRaisesRegex(ValueError, "reviewed log"):
            gate.check(self.root, "HEAD")

    def test_refusals(self):
        for update in (dict(decision=""), dict(why="TODO"), dict(test="Remove the pulse"),
                       dict(why="No specific evidence is discussed here"), dict(lead={})):
            review = deepcopy(self.review)
            review["responses"][0].update(update)
            with self.subTest(update=update), self.assertRaises(ValueError):
                gate.validate(review, self.title, self.expected)
        file = self.root / "answer.json"
        file.write_text(json.dumps(self.review))
        with patch.object(os, "environ", dict(os.environ, PANDORA_HISTORIAN="0")), self.assertRaisesRegex(ValueError, "disabled"):
            gate.read_review(self.root, self.title, file)

    def test_highlife(self):
        repo = Path(__file__).resolve().parents[1]
        review = gate.prepare(repo, ("HEAD", [self.study]), "HighLife patches")
        self.assertIn("511", review["responses"][0]["lead"]["finding"])
        self.assertIn("94-95%", review["responses"][1]["lead"]["finding"])
        with self.assertRaisesRegex(ValueError, "every history"):
            gate.validate(dict(review, responses=review["responses"][1:]), review["title"], review)

    def test_card_start(self):
        src = Path(__file__).resolve().parents[1]
        for path in ("research.py", "log/new.py", "pandora/__init__.py", "pandora/intake.py",
                     "pandora/historian.py", "pandora/ship.py", "mendel/research.py",
                     "mendel/experiment.py", "librarian/health.py", "oppenheimer/flags.py",
                     "debt/_common.py"):
            (self.root / path).parent.mkdir(exist_ok=True)
            shutil.copyfile(src/path, self.root/path)
        command = [sys.executable, "-B", "-S", "research.py", "start",
                   "Can an echo persist?", "--title", self.title]
        def run(*extra):
            return subprocess.run(command + list(extra), cwd=self.root, capture_output=True,
                                  env=dict(os.environ, PANDORA_HISTORIAN="1"))
        missing = run()
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn(b"--history", missing.stderr)
        self.assertFalse(list((self.root/"log").glob("*/*.md")))
        self.assertFalse((self.root/"experiments").exists())
        (self.root/"response.json").write_text(json.dumps(self.review))
        result = run("--history", "response.json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("<!-- card -->", (self.root/result.stdout.decode().strip()).read_text(encoding="utf8"))
        self.git("add", ".")
        self.assertEqual(gate.check(self.root, "HEAD"), 1)

    def test_packet(self):
        root = Path(__file__).resolve().parents[1]
        path = self.root / self.log
        path.parent.mkdir(parents=True)
        path.write_text("Public result\n")
        gate.save(self.root, self.log, self.review)
        packet = subprocess.check_output([sys.executable, root/"research.py", "packet", path])
        self.assertIn(b"Public result", packet)
        self.assertNotIn(b"pulse could persist", packet)
