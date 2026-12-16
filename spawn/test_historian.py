import contextlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from spawn import director, historian


class History(unittest.TestCase):
    def exercise(self, vcs):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def run(*args):
                subprocess.run([vcs, *args], cwd=root, check=True, capture_output=True)

            run("init")
            old = root / "old file.txt"
            new = root / "new file.txt"
            old.write_bytes(b"first\n")
            run("add", old.name)
            if vcs == "git":
                commit = ("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit")
                rev = "HEAD"
            else:
                commit = ("commit", "-u", "Test")
                rev = "."
            run(*commit, "-m", "first")
            first, data = historian.snapshot(root, vcs, rev, old.name)
            self.assertEqual(data, b"first\n")
            run("mv", old.name, new.name)
            new.write_bytes(b"second\n")
            if vcs == "git":
                run("add", new.name)
            run(*commit, "-m", "second")
            new.write_bytes(b"uncommitted")
            output = io.StringIO()
            args = ["historian", new.name, "--repo", tmp, "--before", first["revision"],
                    "--old-path", old.name, "--text"]
            with patch("sys.argv", args), contextlib.redirect_stdout(output):
                historian.main()
            report = json.loads(output.getvalue())
            self.assertEqual(report["before"], first)
            self.assertEqual(report["comparison"], "changed")
            self.assertEqual(report["diff"][-2:], ["-first\n", "+second\n"])
            self.assertEqual(new.read_bytes(), b"uncommitted")
            self.assertIsNone(historian.snapshot(root, vcs, rev, old.name)[1])
            with self.assertRaises(ValueError):
                historian.snapshot(root, vcs, "unknown-revision", new.name)
            with self.assertRaises(ValueError):
                historian.snapshot(root, vcs, rev, "../outside")

    def test_git(self):
        self.exercise("git")

    @unittest.skipUnless(shutil.which("hg"), "Mercurial unavailable")
    def test_hg(self):
        self.exercise("hg")

    def test_stale_question(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(director, "ROOT", Path(tmp)):
            file = Path(tmp) / "receipt"
            file.write_bytes(b"first")
            question = dict(id="q", project="lab", evidence=["receipt"],
                            hashes={"receipt": director.fingerprint("receipt")})
            finding = dict(id="f", project="lab", answers="q", evidence=[], hashes={})
            with patch.object(director, "read_book", return_value={"q": question, "f": finding}):
                self.assertEqual(historian.lead("f")[0]["changed_or_missing"], [])
                file.write_bytes(b"second")
                self.assertEqual(historian.lead("f")[0]["changed_or_missing"], ["receipt"])
