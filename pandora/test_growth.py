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

    def test_selective_camera(self):
        self.assertIn("fresh | live | 8.67", self.cli("look-report"))

    def test_cut_camera(self):
        self.assertIn("fresh | cut | 0", self.cli("look-report"))

    def test_changed_view(self):
        self.assertIn("fresh-agreement | [4, 5, 6]", self.cli("noise-report"))

    def test_unchanged_view(self):
        self.assertIn("repeat-agreement | [360, 360, 360]", self.cli("noise-report"))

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

    def test_joint_repair(self):
        from .cognition import compress, undo
        rows = [dict(input=i, observed=not (i & 3 and i & 12)) for i in range(16)]
        rule = compress(rows)
        self.assertEqual(rule, [5, 6, 9, 10])
        self.assertEqual(undo(rule, 7), 4)

    def test_restoring_interaction(self):
        from .cognition import compress, undo
        rows = [dict(input=i, observed=i in (0, 3)) for i in range(4)]
        self.assertIsNone(compress(rows))
        self.assertIsNone(undo(None, 3))

    def test_challenge_supersets(self):
        from .recovery import reopen, repair
        study = dict(history=[dict(input=x, observed=x == 0) for x in range(3)],
                     forecast=[True, False, False, False], rule=[1, 2])
        result = reopen(study, lambda x: x == 3)
        table = result["model"]["forecast"]
        self.assertEqual(table, [True, False, False, True])
        self.assertEqual(repair(table, 3), 0)

    def test_unstable_evidence(self):
        from .recovery import remember, repair
        with self.assertRaises(ValueError):
            remember({1: True}, 1, False)
        self.assertIsNone(repair([True, None], 1))

    def test_lookup(self):
        hit = g.brief("sparse checkout startup")[0]
        self.assertEqual(hit["control"], "test_failure")
        self.assertEqual(g.brief("zzzzzzzzzz"), [])

    def test_gate(self):
        cases = json.loads(Path(g.__file__).with_name("growth_cases.json").read_text(encoding="utf8"))
        for bad in ({"control":cases[0]["test"]}, {"test":"test_invented"}, {"tried":""}):
            with self.assertRaises(ValueError):
                g.validate([cases[0] | bad], Practice)

    def joint_value(self, price):
        from .curiosity import Planner
        rows = [dict(a=a, b=b, t=a != b) for a in (True, False) for b in (True, False)]
        return Planner(rows, "t", dict(a=price, b=price))

    def test_joint_value(self):
        plan = self.joint_value(5)
        self.assertEqual(plan.decide({}, 1)["action"], "abstain")
        self.assertEqual(plan.decide({}, 2)["expected"], 10)

    def test_expensive_question(self):
        self.assertEqual(self.joint_value(20).decide({}, 3)["action"], "abstain")

    def test_child_question(self):
        from .animal_hive import ground, hive
        with patch.object(hive, "consult", side_effect=["NONE", "horse"]) as consult:
            self.assertEqual(ground("Draw a foal.")["choice"], "HORSE")
            self.assertEqual(consult.call_count, 2)
        with patch.object(hive, "consult", return_value="HORSE") as consult:
            self.assertEqual(ground("Draw a horse.")["choice"], "HORSE")
            self.assertEqual(consult.call_count, 1)

    def test_conflicting_animals(self):
        from .animal_hive import ground, hive
        with patch.object(hive, "consult", side_effect=["KOALA", "cat"]):
            self.assertEqual(ground("Draw a kitten.")["choice"], "NONE")
        with patch.object(hive, "consult", return_value="CAT"):
            self.assertEqual(ground("Draw a dog.")["choice"], "NONE")

    def test_description_evidence(self):
        from .descriptions import load
        reader = load()
        for word, species in zip(("puppy", "kitten", "foal", "lamb"), ("DOG", "CAT", "HORSE", "SHEEP")):
            reply = reader.read(word)
            self.assertEqual(reply["choice"], species)
            self.assertIn(species.lower(), reply["evidence"][0]["description"])

    def test_missing_reference(self):
        from .descriptions import load
        reader = load()
        self.assertEqual(reader.read("duckling")["species"], "duck")
        for word in ("duckling", "gosling", "calf", "cub"):
            self.assertEqual(reader.read(word)["choice"], "NONE")

    def test_puppy_age_port(self):
        from .shared_picture import caption, parse
        juvenile = parse("Draw a puppy in a blue frame with a dot on the right.")
        adult = parse("Draw a dog in a blue frame with a dot on the right.")
        self.assertNotEqual(juvenile[0], adult[0])
        self.assertEqual(juvenile[1:], adult[1:])
        self.assertEqual(caption(juvenile),"A puppy in a blue frame with a dot on the right.")

    def test_no_caption_from_missing_evidence(self):
        from .shared_picture import caption, parse
        self.assertEqual(caption([None, 2, 1]), "Unresolved.")
        with self.assertRaises(ValueError):
            parse("A puppy smiling under the stars.")

    def test_picture_growth_route(self):
        from .__main__ import parser
        args = parser().parse_args(["picture-growth", "lesson", "--lessons","blurry","clear"])
        self.assertEqual(args.lessons, ["blurry", "clear"])
        self.assertIsNone(args.resume)

    def test_picture_growth_missing_input(self):
        from .__main__ import parser
        with patch("sys.stderr"), self.assertRaises(SystemExit):
            parser().parse_args(["picture-growth","lesson","--lessons","grow"])
