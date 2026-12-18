"""Integration checks use disposable repositories, never the project queue."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest


class Queue(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.main = self.root / 'main'
        self.other = self.root / 'other'
        self.folder = self.main / '.git' / 'lab'
        subprocess.run(['git', 'init', '-q', self.main], check=True)
        from pandora.intake import prepare
        study = dict(id="sense", title="Sense", parts=[], question="Sense a pulse?",
                     limits="One fixture", control="Remove the pulse and measure the response")
        catalog = self.main / 'docs/argiope/catalog.json'
        catalog.parent.mkdir(parents=True)
        catalog.write_text(json.dumps(dict(experiments=[dict(genome=study)])))
        subprocess.run(['git', '-C', self.main, 'add', '.'], check=True)
        self.review = self.root / 'review.json'
        data = prepare(self.main, ("fixture", [study]), "Sense Δ")
        data["responses"][0].update(decision="challenge", why="The pulse may outlast the sampling window",
                                    test="Delay sampling until the signal has decayed")
        self.review.write_text(json.dumps(data))
        subprocess.run(['git', '-C', self.main, '-c', 'user.name=Test',
                        '-c', 'user.email=test@example.org', 'commit', '-qm', 'empty',
                        '--allow-empty', '--no-gpg-sign'], check=True)
        subprocess.run(['git', '-C', self.main, 'worktree', 'add', '-q',
                        '--detach', self.other], check=True)

    def run_lab(self, *args, cwd=None, ok=True):
        p = subprocess.run([sys.executable, '-X', 'utf8', Path(__file__).with_name('lab.py'),
                            *args], cwd=cwd or self.main, capture_output=True, encoding='utf8')
        if ok is None:
            return p
        self.assertEqual(p.returncode, 0 if ok else 1, p.stderr + p.stdout)
        return (p.stdout if ok else p.stderr).strip()

    def add(self, key, *args):
        return self.run_lab('add', key, '--title', 'Sense Δ', '--observation', 'A missed cue',
                            '--test', 'Replay', '--retirement', 'All pass', *args)

    def test_missing_history(self):
        self.add('sense')
        self.assertIn('--history', self.run_lab('claim', 'sense', '--worker', 'a', ok=False))
        self.assertIn('sense', self.run_lab('ready'))

    def test_race(self):
        self.add('sense')
        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(lambda tree: self.run_lab(
                'claim', '1', '--worker', tree.name, '--history', self.review, cwd=tree, ok=None), [self.main, self.other]))
        self.assertEqual(sorted(p.returncode for p in results), [0, 1])
        self.assertIn('while claimed', next(p.stderr for p in results if p.returncode))
        winner, loser = (self.main, self.other) if not results[0].returncode else (self.other, self.main)
        self.assertIn(str(winner), self.run_lab('claimed', cwd=loser))
        self.run_lab('release', '1', '--reason', 'stale', cwd=loser, ok=False)
        self.run_lab('release', '1', '--reason', 'handoff', cwd=winner)
        self.run_lab('claim', 'sense', '--worker', 'fresh', '--history', self.review, cwd=loser)

    def test_dependencies(self):
        self.add('sense', '--deferred')
        self.add('flight', '--needs', 'sense', '--creatures', 'fly, BOLT')
        self.assertIn('flight', self.run_lab('depends-on', 'sense'))
        self.assertIn('flight', self.run_lab('blocked', '--creature', 'bolt'))
        self.run_lab('claim', 'flight', '--worker', 'a', ok=False)
        self.assertIn('cycle', self.run_lab('edit', 'sense', '--needs', 'flight', ok=False))
        self.run_lab('resume', 'sense')
        self.run_lab('claim', 'sense', '--worker', 'a', '--history', self.review, '--worktree', self.other)
        self.run_lab('resolve', 'sense', '--evidence', 'proof.md', cwd=self.other, ok=False)
        self.assertIn('flight', self.run_lab('blocked'))
        (self.other / 'proof.md').write_text('result')
        self.run_lab('resolve', 'sense', '--evidence', 'proof.md', cwd=self.other)
        self.assertIn('flight', self.run_lab('ready', '--creature', 'fly'))
        self.assertIn('proof.md', (self.folder / 'BACKLOG.md').read_text(encoding='utf8'))

    def test_recovery(self):
        self.add('sense')
        self.run_lab('defer', 'sense', '--reason', 'waiting for bench')
        for filename, expected in [('previous.sql', 'open'), ('queue.sql', 'deferred')]:
            db = sqlite3.connect(':memory:')
            try:
                db.executescript((self.folder / filename).read_text(encoding='utf8'))
                self.assertEqual(db.execute('SELECT state FROM item').fetchone()[0], expected)
            finally:
                db.close()
        db = sqlite3.connect(self.run_lab('backup'))
        try:
            self.assertEqual(db.execute('SELECT title FROM item').fetchone()[0], 'Sense Δ')
        finally:
            db.close()


if __name__ == '__main__':
    unittest.main()
