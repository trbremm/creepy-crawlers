"""Replay in a private temporary workbench, including cold processes."""
import http.client
import json
import os
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

from . import growth as g
from .catalog import ROOT


class Practice(unittest.TestCase):
    phrase = "teach yourself a question"

    @classmethod
    def setUpClass(cls):
        cls.entries = g.catalog()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "practice.sqlite3"
        self.enterContext(patch.object(os, "environ", os.environ.copy()))
        self.enterContext(patch.dict(os.environ, PANDORA_NEEDS_DB=str(self.path), PANDORA_GROWTH="1"))

    def cli(self, *args, lines=None):
        result = subprocess.run([sys.executable, "-B", "-S", "-m", "pandora", *args],
                              cwd=ROOT, env=os.environ, input=lines, encoding="utf8", capture_output=True,
                              timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_restart(self):
        self.assertIn(g.NO_MATCH, self.cli("ask", self.phrase))
        self.cli("growth", "teach", self.phrase, "pandora.learn")
        self.assertIn("pandora.learn |", self.cli("ask", self.phrase.upper()+"?"))
        self.assertIn("pandora.learn |", self.cli("chat", lines=self.phrase+"\nquit\n"))
        self.assertEqual(g.report()["corrections"], 1)
        self.assertEqual(g.reply(self.entries, self.phrase)[0], g.NO_MATCH)

    def test_forget_and_change(self):
        g.teach(self.entries, self.phrase, "pandora.learn")
        self.assertEqual(g.interact(self.entries, self.phrase+" xyzzy")[0], g.NO_MATCH)
        with self.assertRaises(ValueError):
            g.teach(self.entries, self.phrase, "pandora.neural")
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            g.teach(self.entries, self.phrase, "pandora.it")
        with patch.object(g, "replay", side_effect=ValueError("supplier retired")):
            self.assertEqual(g.interact(self.entries, self.phrase)[0], g.NO_MATCH)
        self.cli("growth", "forget", self.phrase)
        self.assertEqual(g.interact(self.entries, self.phrase)[0], g.NO_MATCH)
        with self.assertRaises(ValueError):
            g.teach(self.entries, "help", "pandora.learn")

    def test_reorder(self):
        _, items = g.interact(self.entries, "tools")
        self.assertGreater(len(items), 1)
        g.interact(self.entries, "show 1", items)
        with patch.object(g, "reply", return_value=("results", items[::-1])):
            text, options = g.interact(self.entries, "tools")
        self.assertEqual(options, items[::-1])
        self.assertIn(f"{len(items)} ({items[0]})", text)

    def test_split_and_tie(self):
        _, items = g.interact(self.entries, "tools")
        g.interact(self.entries, items[0], items)
        with patch.object(g, "reply", return_value=("results", items[:-1])):
            self.assertEqual(g.interact(self.entries, "tools")[0], "results")
        g.interact(self.entries, items[1], items)
        self.assertNotIn("Previously chosen", g.interact(self.entries, "tools")[0])
        self.assertEqual(g.report()["selections"], 2)

    def test_sparse(self):
        sparse = self.path.parent / "pandora"
        sparse.mkdir()
        for path in (ROOT / "pandora").glob("*.py"):
            shutil.copy(path, sparse)
        shutil.copy(ROOT / "pandora/growth_cases.json", sparse)
        command = [sys.executable, "-B", "-S", "-m", "pandora", "growth", "brief", "sparse"]
        proc = subprocess.run(command, cwd=sparse.parent, env=os.environ,
                              capture_output=True, encoding="utf8", timeout=30)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["local_cases"][0]["test"], "test_sparse")
        from . import __main__ as cli
        with patch.object(cli, "parser", side_effect=ModuleNotFoundError("volumes")), \
                patch.object(sys, "argv", ["pandora", "growth"]), patch("builtins.print"):
            self.assertEqual(cli.main(), 0)
            with patch.object(sys, "argv", ["pandora", "doctor"]):
                with self.assertRaises(ModuleNotFoundError):
                    cli.main()
        self.assertEqual(g.report()["commands_needing_attention"][0]["command"], "startup")

    def test_failure(self):
        for _ in range(2):
            self.assertEqual(g.run("ship", lambda: 3), 3)
        with self.assertRaises(ValueError):
            g.run("verify", lambda: int("invalid"))
        self.assertEqual(g.report()["commands_needing_attention"],
                         [dict(command="ship", failures=2), dict(command="verify", failures=1)])
        for _ in range(2):
            self.cli("growth", "obstacle", "local replay", "lookup", "hand copy", "compare outputs")
        self.assertEqual(g.report()["blockers"], [dict(id=1, attempts=2)])
        self.assertEqual(g.report()["corrections"], 0)

    def test_privacy(self):
        secret = "xyzzy never retain this message"
        with patch.dict(os.environ, PANDORA_GROWTH="0"):
            self.assertEqual(g.interact(self.entries, secret)[0], g.NO_MATCH)
            self.assertFalse(self.path.exists())
        g.interact(self.entries, secret)
        self.assertNotIn(secret.encode(), self.path.read_bytes())
        self.assertNotIn(secret, json.dumps(g.report()))
        with patch.dict(os.environ, PANDORA_NEEDS_DB=str(self.path.parent)), patch("builtins.print"):
            self.assertEqual(g.interact(self.entries, "help"), g.reply(self.entries, "help"))

    def test_web(self):
        from .server import build_server
        g.teach(self.entries, self.phrase, "pandora.learn")
        with build_server(self.entries) as server:
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                conn = http.client.HTTPConnection(server.host, timeout=10)
                conn.request("POST", "/chat", json.dumps({"message": self.phrase}),
                             {"Origin": "http://"+server.host, "Content-Type": "application/json"})
                result = json.loads(conn.getresponse().read())
                conn.close()
                self.assertIn("pandora.learn |", result["answer"])
                self.assertIsNone(result["need"])
            finally:
                server.shutdown()
                worker.join()

    def test_lookup(self):
        hit = g.brief("sparse checkout startup")[0]
        self.assertEqual(hit["control"], "test_failure")
        self.assertEqual(g.brief("zzzzzzzzzz"), [])

    def test_gate(self):
        cases = json.loads(Path(g.__file__).with_name("growth_cases.json").read_text(encoding="utf8"))
        for bad in ({"control":cases[0]["test"]}, {"test":"test_invented"}, {"tried":""}):
            with self.assertRaises(ValueError):
                g.validate([cases[0] | bad], Practice)

    def test_dream_design(self):
        from .dream_dna import generate, select
        row = dict(mask=7, places=5, stalls=14, slip=0, grade=.01, lightLevels=12)
        child = generate(row, 4, None)
        self.assertEqual(child["mask"], 6)
        self.assertEqual(child["position"], [.036, .036])
        self.assertNotEqual(child["offset"], child["gripOffset"])
        changed = generate(dict(row, stalls=0, places=11, slip=5), 4, child)
        self.assertEqual(changed["mask"], 4)
        self.assertNotEqual(child["position"], changed["position"])
        self.assertNotEqual(changed["offset"], child["offset"])
        rows = [row, dict(row, mask=0), dict(row, mask=6, slip=100)]
        trials = [dict(rms=v) for v in (.11, .13, .08)]
        self.assertEqual(select(rows, trials, trials), 2)
        self.assertEqual(select(rows, trials, trials, fixed=True), 0)

    def test_dream_control(self):
        from .dream_dna import select, tissue
        a = dict(mask=0, places=6, stalls=1)
        b = dict(mask=2, places=9, stalls=0, slip=0)
        self.assertEqual(select([a,b], [a,b], [a,b]), 0)
        b["slip"] = 1
        self.assertEqual(select([a,b], [a,b], [b,a]), 0)
        self.assertEqual(select([a,b], [a,b], [a,b]), 1)
        with self.assertRaises(ValueError):
            tissue(dict(tick=179, memory={"test":1}))
