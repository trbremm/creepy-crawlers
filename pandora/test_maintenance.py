"""Exercise file selection independently of filesystem compression support."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from . import maintenance as disk


class Storage(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.git("init", "-q")
        self.git("config", "core.autocrlf", "false")
        self.large = b"[" + b"0," * (disk.MIN_BYTES // 2) + b"1]"
        self.result = self.write("toy/results/one.json")
        self.git("add", ".")
        self.commit()

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root)

    def commit(self):
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                 "-c", "commit.gpgsign=false", "commit", "-qm", "test")

    def write(self, name):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(self.large)
        return path

    def test_inventory(self):
        for name in ("other/results/nested/trace.jsonl", "toy/results/a.json.gz",
                     "toy/results/tiny.json", "toy/results/genome.json", "toy/data.json",
                     "toy/results/dirty.json", "toy/results/staged.json", "toy/results/missing.json"):
            self.write(name)
        (self.result.parent / "tiny.json").write_bytes(b"[]")
        self.git("add", ".")
        self.commit()
        self.write("toy/results/untracked.json")
        (self.result.parent / "missing.json").unlink()
        for name in ("dirty.json", "staged.json"):
            (self.result.parent / name).write_bytes(self.large + b" ")
        self.git("add", "toy/results/staged.json")
        self.assertEqual({p.name for p, _ in disk.candidates(self.root)}, {"one.json", "trace.jsonl"})

    def test_sparse_and_assumed_clean(self):
        for flag, undo in (("--skip-worktree", "--no-skip-worktree"),
                           ("--assume-unchanged", "--no-assume-unchanged")):
            self.git("update-index", flag, "toy/results/one.json")
            self.assertEqual(list(disk.candidates(self.root)), [])
            self.git("update-index", undo, "toy/results/one.json")

    def test_no_linked_data(self):
        os.link(self.result, self.root / "other.json")
        self.assertEqual(list(disk.candidates(self.root)), [])

    def test_preview_and_failure(self):
        with patch.object(disk, "compress", side_effect=OSError("cannot compress")) as action:
            with patch.object(disk, "available", return_value=True):
                report = disk.maintain(self.root, dry_run=True)
                action.assert_not_called()
                self.assertEqual(report["candidates"], 1)
                report = disk.maintain(self.root)
                self.assertEqual(report["verified"], 0)
                self.assertIn("cannot compress", report["errors"][0]["error"])
            with patch.object(disk, "available", return_value=False):
                self.assertEqual(disk.maintain(self.root)["backend"], "unavailable")
                action.assert_called_once()

    def test_detect_changed_bytes(self):
        with patch.object(disk, "disk_bytes", return_value=100), \
                patch.object(disk, "os", environ={"SystemRoot": "Windows"}), \
                patch.object(disk.subprocess, "run", side_effect=lambda *a, **k: self.result.write_bytes(b"[]")):
            with self.assertRaisesRegex(OSError, "content changed"):
                disk.compress(self.result)

    @unittest.skipUnless(os.name == "nt", "requires Windows NTFS")
    def test_real_round_trip(self):
        if not disk.available(self.root):
            self.skipTest("temporary volume lacks NTFS compression")
        if not disk.maintain(self.root, dry_run=True)["candidates"]:
            self.skipTest("temporary directory already compressed")
        report = disk.maintain(self.root)
        self.assertEqual(report["errors"], [])
        self.assertGreater(report["saved_bytes"], 0)
        self.assertEqual(report["verified"], 1)
        self.assertEqual(self.result.read_bytes(), self.large)
        self.assertEqual(self.git("status", "--porcelain"), b"")
        self.assertEqual(disk.maintain(self.root)["already_compressed"], 1)
