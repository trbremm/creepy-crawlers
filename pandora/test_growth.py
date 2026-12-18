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

    def fixture(self):
        from . import exchange
        root = self.path.parent
        path = root / "docs/argiope/catalog.json"
        path.parent.mkdir(parents=True)
        source = "log/2026-12-18/0100-synthetic.md"
        (root/source).parent.mkdir(parents=True)
        (root/source).write_bytes(b"synthetic")
        card = dict.fromkeys(exchange.FIELDS, "synthetic")
        card.update(phase="ship", id="violet-widgets", sources=[source], control="cut one wire")
        record = dict(genome=card, sha256={source: exchange.hashlib.sha256(b"synthetic").hexdigest()})
        path.write_text(json.dumps(dict(experiments=[record])))
        self.enterContext(patch.object(exchange, "ROOT", root))
        return path, root/source

    def test_repeat_gap(self):
        from . import exchange
        task = "zirconium sandstone"
        with patch.dict(os.environ, PANDORA_GROWTH="0"):
            self.assertNotIn("search", g.work_brief(task))
            self.assertFalse(self.path.exists())
        self.assertEqual(g.work_brief(task)["search"]["misses"], 1)
        gap = json.loads(self.cli("growth", "brief", task.upper()+"?"))["search"]
        self.assertIn("Repeated gap", gap["next_check"])
        self.assertEqual(g.work_brief(task+" extra")["search"]["misses"], 1)
        self.fixture()
        key = exchange.recall("violet widgets")[0]["key"]
        exchange.review(key, "local", task)
        found = g.work_brief(task)["search"]
        self.assertEqual(found["outcome"], "candidate")
        self.assertEqual(found["misses"], 2)
        self.assertIn("Replay", found["next_check"])
        self.assertNotIn(b"zirconium", self.path.read_bytes())

    def test_transfer_warning(self):
        from . import exchange
        self.fixture()
        key = exchange.recall("violet widgets")[0]["key"]
        exchange.review(key, "assisted", "plasma density")
        hit = exchange.recall("Exclude plasma density and measure pressure")[0]
        self.assertTrue(hit["transfer_only"])
        self.assertIn("requested measurement", hit["next_check"])
        self.assertFalse(exchange.recall("plasma density violet widgets")[0]["transfer_only"])
        with patch.dict(os.environ, PANDORA_GROWTH="0"):
            self.assertEqual(exchange.recall("plasma density"), [])

    def test_share(self):
        from . import exchange
        path, source = self.fixture()
        exchange.after_build(0)
        exchange.after_build(0)
        self.assertEqual(g.report()["indexed_revisions"], 1)
        key = exchange.recall("violet widgets")[0]["key"]
        source.write_bytes(b"changed")
        self.assertEqual(exchange.recall("violet widgets")[0]["first_source"], "changed")
        path.unlink()
        self.assertFalse(exchange.recall("violet widgets")[0]["in_checkout"])
        task = "zirconium sandstone"
        self.assertFalse(exchange.recall(task))
        self.cli("growth", "review", key, "assisted", task)
        hit = json.loads(self.cli("growth", "brief", task+" sorting"))["research"][0]
        self.assertEqual(hit["key"], key)
        self.assertEqual(hit["control"], "cut one wire")
        self.assertEqual(hit["outcomes"], ["assisted"])
        self.assertIn("Historical", hit["next_check"])
        self.assertNotIn(b"zirconium", self.path.read_bytes())

    def test_transfer_control(self):
        from . import exchange
        path, _ = self.fixture()
        exchange.after_build(1)
        self.assertFalse(self.path.exists())
        key = exchange.recall("violet widgets")[0]["key"]
        task = "zirconium sandstone"
        with patch.dict(os.environ, PANDORA_GROWTH="0"):
            self.assertFalse(exchange.recall("violet widgets"))
            self.assertEqual(exchange.sync(), 0)
            with self.assertRaises(ValueError):
                exchange.review(key, "local", task)
        for label in ("local", "local", "failed"):
            exchange.review(key, label, task)
        self.assertEqual(g.report()["transfers"], {"local":1, "failed":1})
        self.assertFalse(exchange.recall("zirconium"))
        self.assertIn("Challenge", exchange.recall(task)[0]["next_check"])
        data = json.loads(path.read_text())
        data["experiments"][0]["genome"]["control"] = "cut the other wire"
        path.write_text(json.dumps(data))
        hits = exchange.recall("violet widgets")
        self.assertEqual(len(hits), 2)
        self.assertNotEqual(hits[0]["key"], key)
        self.assertFalse(exchange.recall(task)[0]["in_checkout"])
        with self.assertRaises(ValueError):
            exchange.review("absent", "local", task)

    def test_consult(self):
        from . import hive
        with patch.object(hive, "_consult", side_effect=["private answer", TimeoutError, "paused"]):
            self.assertEqual(hive.consult("secret role", "private prompt"), "private answer")
            with self.assertRaises(TimeoutError):
                hive.consult("secret role", "private prompt")
            with patch.dict(os.environ, PANDORA_GROWTH="0"):
                self.assertEqual(hive.consult("secret role", "private prompt"), "paused")
        self.assertNotIn(b"private", self.path.read_bytes())
        self.assertEqual([r["outcome"] for r in g.report()["totals"]], ["answered", "timeout"])
        with patch.dict(os.environ, PANDORA_NEEDS_DB=str(self.path.parent)), patch("builtins.print"):
            with patch.object(hive, "_consult", return_value="unchanged"):
                self.assertEqual(hive.consult("secret role", "private prompt"), "unchanged")
