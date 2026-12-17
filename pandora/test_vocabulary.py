"""Cross-process language boundary tests. No real user memory or external model."""
import http.client
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from . import needs, vocabulary as words
from .catalog import ROOT, catalog, reply
from .lexicon import Shelf
from .server import build_server


class LivingWords(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = catalog()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name,value in (("PANDORA_WORDS","on"),
                           ("PANDORA_NEEDS_DB",str(self.root/"needs.sqlite3")),
                           ("PANDORA_WORDS_DB",str(self.root/"language.sqlite3"))):
            if name in os.environ:
                self.addCleanup(os.environ.__setitem__,name,os.environ[name])
            else:
                self.addCleanup(os.environ.pop,name,None)
            os.environ[name] = value
        self.s = Shelf()

    def cli(self, *args, stdin="", status=0):
        child = subprocess.run([sys.executable,"-B","-S","-m","pandora",*args],
                               cwd=ROOT, input=stdin, encoding="utf-8", capture_output=True)
        self.assertEqual(child.returncode,status,child.stderr)
        return child.stdout

    def test_agent_to_web_to_terminal(self):
        heard = self.cli("words","--source","chomsky","hear","lantern reed means a flowering stem")
        self.assertEqual(json.loads(heard),dict(proposed=1,matches=[]))
        self.cli("words","--source","chomsky","approve","1",status=1)
        self.assertFalse(words.context("lantern reed"))
        with build_server(self.entries) as server:
            worker = threading.Thread(target=server.serve_forever,daemon=True)
            worker.start()
            def chat(line):
                con = http.client.HTTPConnection(server.host, timeout=30)
                con.request("POST","/chat",json.dumps(dict(message=line)),
                            {"Origin":"http://"+server.host,"Content-Type":"application/json"})
                response = con.getresponse()
                self.assertEqual(response.status,200)
                data = json.loads(response.read())
                con.close()
                return data["answer"] + json.dumps(data.get("proposals",[]))
            try:
                self.assertIn("agent:chomsky",chat("/words pending"))
                self.assertIn("approve #1",chat("/words approve 1"))
                self.assertIn("flowering stem",chat("What does lantern   reed mean?"))
            finally:
                server.shutdown()
                worker.join()
        self.assertIn("flowering stem",self.cli("chat",stdin="lantern reed\nquit\n"))
        packet = json.loads(self.cli("port","check","agentic","inspect lantern reed"))
        self.assertEqual(packet["request"],"inspect lantern reed")
        self.assertEqual(packet["vocabulary"][0]["id"],1)
        self.assertIn("lantern",self.cli("words","recurring"))
        self.cli("words","forget","1")
        self.assertFalse(Shelf().match("pandora","lantern reed"))

    def test_launched_agent(self):
        script = "import sys; assert sys.stdin.read()=='NEWS: study reeds\\n';print('glowfin means light organ')"
        self.assertEqual(self.cli("brief","NEWS","study reeds","--agent",sys.executable,
                                  "-c",script),"glowfin means light organ\n")
        self.assertEqual(self.s.entries("pandora")[0]["source"],"agent.reply")
        self.assertFalse(words.context("glowfin"))
        self.cli("brief","NEWS","study reeds","--agent",sys.executable,"-c",
                 "print('badger means wrong');exit(7)",status=7)
        self.assertEqual(len(self.s.entries("pandora")),1)

    def test_conflict_scope_and_cut(self):
        def say(t):
            return words.respond(self.entries,t)[0]
        self.assertIn("Proposed",say("Lantern reed means flower"))
        self.assertFalse(words.context("lantern reed"))
        say("/words approve 1")
        say("/words @sketch propose lantern reed = Draw a vine")
        say("/words @sketch approve 2")
        self.assertEqual([r["id"] for r in words.context("lantern reed")],[1])
        self.assertEqual(Shelf().match("sketch","lantern reed")[0]["id"],2)
        self.assertFalse(words.context("lantern reeds"))
        say("lantern reed means sensor")
        say("/words approve 3")
        self.assertIn("Which meaning",say("lantern reed"))
        self.assertIn("Conflicting",words.advisory(words.context("lantern reed")))
        for text in ["blind lantern reed","private lantern reed","password lantern reed"]:
            self.assertFalse(words.context(text))
        raw = reply(self.entries,"lantern reed")
        os.environ["PANDORA_WORDS"]="off"
        self.assertEqual(words.respond(self.entries,"lantern reed"),raw)
        self.assertFalse(words.context("lantern reed"))
        os.environ["PANDORA_WORDS"]="on"
        self.assertEqual(reply(self.entries,"lantern reed"),raw)
        self.assertEqual(say("PROJECT: lantern reed"),"PROJECT: lantern reed")
        self.assertEqual(len(self.s.entries("pandora")),2)
        say("/words clear-counts")
        self.assertEqual(self.s.recurring("pandora"),[])

    def test_needs_and_advice(self):
        self.s.record("pandora","reeflight","a lamp","fixture",approved=True)
        opts = SimpleNamespace(action="hive",request="inspect reeflight",operation="log",
                               out=self.root/"run",experiment=False)
        with patch("pandora.hive.consult",side_effect=["sunrise means dawn","check light"]) as local, \
                patch("pandora.needs.import_run",return_value=dict(id=1,state="open",candidate="")):
            needs.run_observed(self.entries,opts)
        suffix = json.loads((opts.out/"vocabulary.json").read_bytes())["append_to_each_prompt"]
        self.assertIn("a lamp",suffix)
        for name,call in zip(["plan","review"],local.call_args_list):
            original = json.loads((opts.out/(name+".json")).read_bytes())["prompt"]
            self.assertEqual(call.args[1],original+suffix)
        self.assertEqual(self.s.entries("pandora")[0]["source"],"hive.reply")
        with needs.database() as db:
            number = needs.remember(db,dict(goal=opts.request,operation="log"))
            self.assertEqual(needs.report(db,number)[0]["vocabulary"][0]["meaning"],"a lamp")
        opts.experiment = True
        opts.out = self.root/"again"
        with patch("pandora.hive.run") as run,patch("pandora.needs.import_run",
                return_value=dict(id=1,state="open",candidate="")):
            needs.run_observed(self.entries,opts)
            self.assertNotIn("ask",run.call_args.kwargs)
            self.assertEqual(run.call_args.args[2],opts.request)

    def test_counts_and_privacy(self):
        for s in ("owner","agent"):
            words.observe("reeflight reeflight",s)
            words.observe("private moonbeam",s)
            words.observe("secret password means bad",s)
        self.assertEqual(self.s.recurring("pandora"),[("reeflight",2,2)])
        self.assertFalse(self.s.entries("pandora"))
        os.environ["PANDORA_WORDS_DB"]=str(self.root)
        self.assertEqual(words.respond(self.entries,"help"),reply(self.entries,"help"))


if __name__=="__main__":
    unittest.main()
