import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("git_lab.py").resolve()


class OverviewTest(unittest.TestCase):
    def test_linked_checkout(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            repo = root / "main"
            tree = root / "other tree"

            def git(*args, cwd=repo):
                return subprocess.check_output(["git", *args], cwd=cwd)

            def lab(*args):
                return subprocess.check_output([sys.executable, SCRIPT, *args], cwd=tree, text=True)

            repo.mkdir()
            git("init", "-q", "-b", "main")
            git("config", "core.autocrlf", "false")
            git("config", "commit.gpgsign", "false")
            git("config", "user.name", "Test")
            git("config", "user.email", "test@example.org")
            (repo / "first").write_bytes(b"one")
            git("add", "first")
            git("commit", "-qm", "start")
            git("worktree", "add", "-q", "--detach", str(tree))
            (repo / "sample").mkdir()
            (repo / "sample/a b").write_bytes(b"two\n")
            git("add", "sample")
            git("commit", "-qm", "next")
            (tree / "sample").mkdir()
            (tree / "sample/a b").write_bytes(b"two\r\n")
            (tree / "local").write_bytes(b"new")
            (tree / "first").write_bytes(b"changed")
            git("add", "first", cwd=tree)
            before = git("status", "--porcelain", cwd=tree)
            report = lab("--base", "main", "--details")
            for phrase in ("(detached)", "0 ahead, 1 behind", "1  CRLF", "different", "absent from base", "1 modified (staged)"):
                self.assertIn(phrase, report)
            self.assertIn("1 path   1 untracked", lab("--base", "main", "sample"))
            self.assertIn("other tree", lab("--trees", "OTHER"))
            queue = repo / ".git/lab/queue.sqlite3"
            self.assertIn("No local queue", lab("--report", "--base", "main"))
            self.assertFalse(queue.exists())

            def job(*args):
                subprocess.check_output([sys.executable, SCRIPT.with_name("lab.py"), *args], cwd=tree)

            job("add", "cue", "--title", "Test", "--port", "input", "--creatures", "fly",
                "--observation", "seen", "--test", "check", "--retirement", "passed")
            job("claim", "cue", "--worker", "reader")
            git("update-ref", "refs/remotes/origin/main", "main")
            # Reproduce the environment of a Git shell alias in the dirty linked tree.
            git_dir = git("rev-parse", "--absolute-git-dir", cwd=tree).decode().strip()
            report = subprocess.check_output(
                [sys.executable, SCRIPT, "--report"], cwd=tree, text=True,
                env=dict(os.environ, GIT_DIR=git_dir, GIT_INDEX_FILE=str(Path(git_dir) / "index")))
            self.assertIn("clean     merged", report)
            self.assertIn("2 worktrees, 2 merged, 0 without a remote ref, 1 with edits, 0 unchecked", report)
            snapshot = queue.read_bytes()
            report = lab("--report", "reader")
            self.assertIn("claimed cue (reader)", report)
            self.assertIn("edits     merged", report)
            self.assertIn("on remote ref", report)
            self.assertEqual(snapshot, queue.read_bytes())
            self.assertEqual(before, git("status", "--porcelain", cwd=tree))
            git("commit", "-qm", "local", cwd=tree)
            report = lab("--report", "cue")
            self.assertIn("outside base no remote ref", report)
            self.assertIn("1 claimed", lab("--experiments", "cue"))
            job("add", "trial", "--title", "Trial", "--observation", "seen",
                "--test", "check", "--retirement", "passed")
            job("claim", "trial", "--worker", "reader")
            job("resolve", "trial", "--evidence", "sample/a b")
            self.assertIn("1 matches base", lab("--experiments", "trial"))
            self.assertIn("1 absent from base", lab("--experiments", "trial", "--base", "HEAD"))
            (tree / "sample/a b").write_bytes(b"later")
            self.assertIn("1 differs from base", lab("--experiments", "trial"))
            git("worktree", "remove", "--force", str(tree))
            self.assertIn("Claim without registered worktree", lab_from_repo(repo))
            report = subprocess.check_output([sys.executable, SCRIPT, "--experiments"], cwd=repo, text=True)
            self.assertIn("1 in base, local unchecked", report)
            self.assertIn("1 claimed, unregistered", report)


def lab_from_repo(repo):
    return subprocess.check_output([sys.executable, SCRIPT, "--report"], cwd=repo, text=True)
