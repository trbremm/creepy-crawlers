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

    def test_speech(self):
        from . import speech
        from types import SimpleNamespace
        opts = SimpleNamespace(voice=None, guided=True, quiet=False)
        calls = []
        transcripts = iter(["tools", "show the first one"])
        def audio(mode, **fields):
            calls.append(mode)
            if mode == "listen":
                self.assertIn("tools", fields["phrases"])
                return {"text":next(transcripts)}
            self.assertTrue(fields["text"])
        prompts = iter(["", "", "", "", "/quit"])
        with patch("builtins.print") as display:
            self.assertEqual(speech.conversation(self.entries, opts, lambda _:next(prompts), audio), 0)
        self.assertEqual(calls, ["listen","speak","listen","speak"])
        _, choices = g.reply(self.entries, "tools")
        display.assert_any_call(g.reply(self.entries, choices[0])[0])

    def test_speech_control(self):
        from . import speech
        from types import SimpleNamespace
        opts = SimpleNamespace(voice=None, guided=False, quiet=True)
        prompts = iter(["", "", "/skip", "", "hello", "/quit"])
        replies = iter(["", "ignore this", "fine flight"])
        def audio(mode, **fields):
            self.assertEqual(mode, "listen")
            self.assertEqual(fields["phrases"], [])
            return {"text":next(replies)}
        with patch("builtins.print"), patch.object(g,"interact",wraps=g.interact) as chat:
            speech.conversation(self.entries, opts, lambda _:next(prompts), audio)
            chat.assert_called_once_with(self.entries,"hello",[])
        self.assertNotIn(b"fine flight", self.path.read_bytes())

    def test_local_ear(self):
        import array
        from . import local_ear as ear
        bank = self.path.with_suffix(".json")
        pcm = array.array('h', [900, 600, -800, -700] * 2000).tobytes()
        def visit(*answers):
            with patch('builtins.print'), patch('pandora.speech.bridge', side_effect=AssertionError):
                stream = iter(answers + ('/quit',))
                ear.session(self.entries, bank, True, lambda _:next(stream), lambda:pcm)
        visit('/teach','tools','yes')
        row, = json.loads(bank.read_bytes())
        with patch.object(g,'reply',wraps=g.reply) as reply:
            visit('', 'yes')
            reply.assert_called_once_with(self.entries,'tools',[])
        visit('/fix '+row['id'],'hello')
        with patch.object(g,'reply',wraps=g.reply) as reply:
            visit('', 'yes')
            reply.assert_called_once_with(self.entries,'hello',[])
        visit('/fix '+row['id'],'/reject')
        with patch.object(g,'reply',side_effect=AssertionError):
            visit('', 'yes')
        visit('/forget '+row['id'])
        self.assertFalse(bank.exists())

    def test_local_ear_disabled(self):
        from . import local_ear as ear
        from .ear import features, match
        bank = self.path.with_suffix(".json")
        answers = iter(['/teach','tools','no','','/quit'])
        with patch('builtins.print'), patch.object(g,'reply',side_effect=AssertionError):
            ear.session(self.entries,bank,True,lambda _:next(answers),lambda:self.fail('capture'))
        self.assertFalse(bank.exists())
        self.assertIsNone(match([], [[1.0]]))
        self.assertEqual(features(bytes(32000)), [])
        self.assertIsNone(match([dict(text=x,frames=[[1.]]) for x in ('a','b')], [[1.]]))

    def conversation_post(self):
        from . import conversation
        server = conversation.build(self.entries)
        self.addCleanup(server.server_close)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.shutdown)

        def post(path, origin="http://" + server.host, **data):
            conn = http.client.HTTPConnection(server.host, timeout=10)
            try:
                conn.request("POST", path, json.dumps(data),
                             {"Origin": origin, "Content-Type": "application/json"})
                result = conn.getresponse()
                raw = result.read()
                return result.status, raw if result.status == 200 and path == "/say" else json.loads(raw)
            finally:
                conn.close()
        return post

    def test_conversation_page(self):
        from . import speech
        post = self.conversation_post()
        with patch.object(speech, "bridge", return_value={"text":"tools"}) as engine, \
                patch.object(g, "reply", side_effect=AssertionError):
            self.assertEqual(post("/hear", pcm="AAAA"*1200, mode="guided"), (200, {"text":"tools"}))
            self.assertEqual(engine.call_args.kwargs["phrases"], speech.PROMPTS)
        status, result = post("/ask", text="tools")
        self.assertEqual(status, 200)
        prior = result["choices"]
        self.assertEqual(post("/ask", text="show the first one", prior=prior),
                         post("/ask", text=prior[0]))
        with patch.object(speech, "bridge", return_value={"wave":"UklGRg=="}):
            self.assertEqual(post("/say", text=result["spoken"]), (200, b"RIFF"))
        self.assertFalse(self.path.exists())

    def test_conversation_control(self):
        from . import speech, local_ear
        post = self.conversation_post()
        with patch.object(speech, "bridge", side_effect=AssertionError):
            self.assertEqual(post("/say", origin="https://example.com", text="hello")[0], 403)
            self.assertEqual(post("/ask", text="1", prior=["../invalid"])[0], 400)
            self.assertEqual(post("/hear", mode="guided", pcm="AAAA")[0], 400)
            with patch.object(local_ear, "location", return_value=self.path.with_suffix(".missing")):
                self.assertEqual(post("/hear", mode="taught", pcm="AAAA"*1200), (200, {"text":""}))
            self.assertEqual(post("/ask", text="tools")[0], 200)

    def test_phone_pair(self):
        from . import conversation as c
        with c.build(self.entries) as server:
            server.network = c.ipaddress.ip_network("127.0.0.0/8")
            server.code, server.auth = b"01234567", b"Bearer test"
            server.attempt, server.retry = threading.Lock(), 0
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                def post(path, origin=server.origin, token="", **data):
                    conn = http.client.HTTPConnection(server.host, timeout=10)
                    try:
                        conn.request("POST", path, json.dumps(data), {"Origin":origin,
                                     "Content-Type":"application/json", "Authorization":token})
                        result = conn.getresponse()
                        return result.status, json.loads(result.read())
                    finally:
                        conn.close()
                ok, result = post("/pair", code="01234567")
                self.assertEqual(ok, 200)
                token = result["auth"]
                self.assertTrue(post("/ask", token=token, text="tools")[1]["choices"])
                self.assertEqual(post("/hear", token=token, mode="taught")[0], 403)
                self.assertEqual(post("/ask", token=token, origin="https://example.com", text="tools")[0], 403)
                server.auth = b"Bearer rotated"
                self.assertEqual(post("/ask", token=token, text="tools")[0], 403)
                self.assertEqual(post("/pair", code="wrong")[0], 403)
                self.assertEqual(post("/pair", code="01234567")[0], 429)
            finally:
                server.shutdown()

    def test_phone_control(self):
        from . import conversation as c
        with self.assertRaises(ValueError):
            c.build({}, lan="0.0.0.0/0")
        with c.build({}) as server:
            server.network = c.ipaddress.ip_network("192.168.10.0/24")
            self.assertFalse(server.verify_request(server.socket, ("192.168.11.1", 1)))
