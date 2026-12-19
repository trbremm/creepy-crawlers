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

    def pressure(self, free, cut=None):
        from datetime import datetime
        from librarian.homeostasis import regulate, GIB
        from mendel.experiment import load
        body = load(ROOT/"argiope/research-body.json")
        ids = {k for g in body["groups"] for k in g["members"]}
        return regulate(body,dict(ids=ids),datetime(2026,12,19,14),free*GIB,True,cut=cut)

    def test_storage_pressure(self):
        self.assertIn("storage",self.pressure(10)["due"])
        self.assertNotIn("storage",self.pressure(60)["due"])

    def test_storage_disconnected(self):
        self.assertIn("storage",self.pressure(10,"round-trip")["disconnected"])
        self.assertNotIn("storage",self.pressure(10,"round-trip")["due"])

    def test_research_body(self):
        from librarian.relations import pulse
        from mendel.experiment import load
        body = load(ROOT/"argiope/research-body.json")
        reached = pulse(body, "site-antennae")
        self.assertIn("site-biped", reached)
        self.assertEqual(reached, pulse(body, "site-antennae", "second-question"))

    def test_research_cut(self):
        from librarian.relations import pulse
        from mendel.experiment import load
        body = load(ROOT/"argiope/research-body.json")
        # Freeze the original bridge locally. Later comparisons may bypass it.
        body["groups"] = [g for g in body["groups"] if g["id"] in {"blocked", "support", "side-pressure"}]
        left = pulse(body, "site-antennae", "side-pressure")
        right = pulse(body, "site-biped", "side-pressure")
        self.assertFalse(left & right)
        self.assertEqual(left | right, pulse(body, "site-biped"))

    def smooth_study(self, path):
        from mendel.experiment import load
        from argiope.retrofit import adapt
        key = "site-volume-smooth"
        page = load(ROOT/f"experiments/site/{key}.json")
        return adapt(ROOT, [dict(id=key, play=path, routes=page["routes"])])[key]

    def test_ship_binding(self):
        study = self.smooth_study("volume/smooth.html")
        self.assertIn("gain", study["try"])
        self.assertIn("gain =", study["claims"][0][1])
        self.assertEqual(study["status"], "demonstration")

    def test_ship_wrong_target(self):
        with self.assertRaisesRegex(ValueError, "invalid page binding"):
            self.smooth_study("volume/other.html")

    def cli(self, *args, lines=None):
        result = subprocess.run([sys.executable, "-B", "-S", "-m", "pandora", *args],
                              cwd=ROOT, env=os.environ, input=lines, encoding="utf8", capture_output=True,
                              timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_hidden_outcomes(self):
        from .retrofit import outcome_twins
        a = dict(reply=[0,0,1], decision=None, feedback=1, confidence=.98, real=1)
        self.assertTrue(outcome_twins([a],[dict(a,real=0)]))

    def test_visible_outcomes(self):
        from .retrofit import outcome_twins
        a = dict(reply=[0,0,1], decision=None, feedback=1, confidence=.98, real=1)
        self.assertFalse(outcome_twins([a],[dict(a,feedback=0)]))
        with self.assertRaises(ValueError):
            outcome_twins([a],[])

    def test_crossed_retrofit(self):
        from .retrofit import crossed_effects
        self.assertEqual(crossed_effects(90, 84, 65, 50),
                         dict(load=[-6,-15], damage=[-25,-34], interaction=-9))

    def test_crossed_missing(self):
        from .retrofit import crossed_effects
        with self.assertRaises(ValueError):
            crossed_effects(90, 84, None, 50)

    def test_trend_order(self):
        from .retrofit import direction_control
        law = dict(gain=[-2, 0, 3, 5, 1, -3], samples=[1, 0, 2, 1, 1, 1])
        self.assertEqual(direction_control(law, "pooled"), dict(gain=[1,3], samples=[3,3]))
        other = direction_control(law, "reverse")
        self.assertEqual(other["gain"], [3,0,-2,-3,1,5])
        self.assertEqual(direction_control(other, "reverse"), law)

    def test_trend_missing(self):
        from .retrofit import direction_control
        with self.assertRaises(ValueError):
            direction_control(dict(gain=[-2, 0], samples=[1, 1]), "pooled")

    def test_transfer_law(self):
        from .retrofit import transfer_law
        law = dict(gain=[4, 2, 0, -5, -7], samples=[1]*5, recent=[[0]], active=[True])
        self.assertEqual(transfer_law(law, 2), dict(law, recent=[[], []], active=[False]*2))

    def test_reverse_law(self):
        from .retrofit import transfer_law
        law = dict(gain=[2, 1, 0, -1, -2], samples=[1]*5)
        self.assertEqual(transfer_law(law, 2, exchange=True)["gain"], [-2, -1, 0, 1, 2])

    def test_paired_retrofit(self):
        plan=json.loads(self.cli("retrofit","A new test","--body","Seebug","--test","seebug_recovery",
            "--owner","Mendel","--baseline","prior reader","--prediction","recover M",
            "--intervention","sever","--retention","keep K","--next-question","another bug"))
        self.assertEqual(plan["pair"]["theory"],"Turing")
        self.assertIn("seebug_recovery",plan["route"])

    def test_wrong_retrofit(self):
        from .retrofit import plan,compare,FIELDS
        with self.assertRaises(ValueError):
            plan("a","Lab","seebug_recovery","Mendel",dict.fromkeys(FIELDS,"recorded"))
        self.assertEqual(compare({"a":True,"b":False},{"a":False,"b":True})["lost"],["a"])

    def _bug_trials(self):
        path=ROOT/"ouroboros/bug-consequence/live/traces.json"
        return [r["arms"] for r in json.loads(path.read_bytes()) if r["lesson"]!="shuffled"]

    def test_bug_consequence(self):
        trials=self._bug_trials()
        self.assertEqual(len(trials),24)
        for t in trials:
            live=t["live"]
            self.assertTrue(live["correct"] and live["hit"])
            self.assertLess(live["changed"]["requested"],live["changed"]["eye"])

    def test_bug_cuts(self):
        for t in self._bug_trials():
            for arm in ("original","cross","memoryCut","outputCut","motorCut"):
                self.assertFalse(t[arm]["hit"])
            self.assertEqual(t["memoryCut"]["digest"],t["original"]["digest"])

    def test_semantic_update(self):
        r=json.loads(self.cli("seam","--reader","meaning","--audit"))
        b=r["report"]["balanced"]
        self.assertEqual(b["joint"],48)
        self.assertEqual(b["queries"],b["hits"])
        self.assertEqual(r["singles"]["even"],[48,16])

    def test_semantic_controls(self):
        r=json.loads(self.cli("seam","--reader","opposite","--audit"))
        b=r["report"]["balanced"]
        self.assertLess(b["latest_only"],b["hits"])
        self.assertEqual(b["opposite"],0)
        self.assertEqual(b["cut_hits"],0)

    def test_selective_shift(self):
        r=json.loads(self.cli("seam","--reader","select","--audit"))
        self.assertEqual(r["joint"],r["depth"])
        self.assertGreater(r["depth"],0)

    def test_selective_disconnect(self):
        r=json.loads(self.cli("seam","--reader","reverse","--audit"))
        self.assertLess(r["disconnected"],r["joint"])
        self.assertLess(r["swapped"],r["joint"])
        self.assertEqual(r["cut"],0)

    def test_repeated_history(self):
        r=json.loads(self.cli("seam","--reader","reread","--audit"))
        self.assertTrue(r["forward"]["protect"])
        self.assertEqual(r["scores"]["protected"]["complete"],64)

    def test_probe_reversal(self):
        r=json.loads(self.cli("seam","--reader","reread","--audit"))
        self.assertFalse(r["reverse"]["protect"])
        self.assertEqual(r["scores"]["erode"]["intact"],0)

    def test_contact_reader(self):
        r=json.loads(self.cli("seam","--reader","memory","--audit"))
        self.assertEqual(r["directed"]["older"],2*r["strict"])
        self.assertGreater(r["strict"],0)

    def test_rotated_contacts(self):
        r=json.loads(self.cli("seam","--reader","memory","--audit"))
        self.assertLess(r["rotate"],r["live"])

    def test_mixed_reader(self):
        for report in json.loads(self.cli("seam","--reader","strain","--audit")):
            self.assertGreater(report["two"]+report["three"],report["insensitive"])

    def test_frozen_reader(self):
        for report in json.loads(self.cli("seam","--reader","strain","--audit")):
            self.assertLess(report["frozen"],report["two"]+report["three"])

    def test_return_memory(self):
        report=json.loads(self.cli("seam","--audit"))
        self.assertEqual(report["loss-again"]["whole"],16)

    def test_disconnected_return(self):
        report=json.loads(self.cli("seam","--audit"))
        self.assertEqual(report["cut"]["pairs"],0)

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

    def test_argiope_reader(self):
        from argiope.inspector import inspect_studies
        name = "genesis-address"
        gene = json.loads((ROOT/"experiments/genesis-address.json").read_bytes())
        review = inspect_studies(ROOT, {name: gene})[name]
        self.assertEqual(review["reader"], "separated")
        self.assertEqual([(r["conflicts"], r["pairs"]) for r in review["comparison"]],
                         [(9, 21), (0, 12)])

    def test_argiope_missing_input(self):
        from argiope.inspector import inspect_studies
        name = "genesis-address"
        gene = json.loads((ROOT/"experiments/genesis-address.json").read_bytes())
        review = inspect_studies(ROOT, {name: dict(gene, sources=[])})[name]
        self.assertEqual(review["reader"], "invalid")
        self.assertNotIn("comparison", review)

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
        # A new public case can match even "extra". Isolate the no-match
        # vocabulary while retaining the real recall and review path.
        self.enterContext(patch.object(g, "cases", return_value=[]))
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

    def test_dream_timeline(self):
        from .dream_genome import compile_genome, proposal, express
        from .dream_dna import recipe
        journal = '<article id="d2026-12-01"><p>Yang missed a forecast.</p></article>'
        cave = "const stops=[\n [3,'Light','Lumen in dusk','url','try']\n]"
        first = compile_genome(journal, "", [])
        second = compile_genome(journal, cave, [], first)
        self.assertEqual(second["history"][0]["head"], first["head"])
        self.assertEqual(second, compile_genome(journal, cave, [], second))
        self.assertEqual(len(second["genes"]), 2)
        path = self.path.with_suffix(".json")
        path.write_text(json.dumps(second))
        saved = proposal("lumen_peer", 0, path)
        self.assertEqual(express(saved, recipe(0))["mask"], 4)
        self.assertIsNone(proposal("yin", 0, path))
        updated = compile_genome(journal, cave.replace("dusk", "sand").replace("Light", "Floor"), [], second)
        path.write_text(json.dumps(updated))
        self.assertEqual(express(proposal("lumen_peer", 0, path), recipe(0))["mask"], 2)
        self.assertEqual(express(saved, recipe(0))["mask"], 4)
        self.assertEqual(updated["history"][-1]["retired"], [saved["gene"]])

    def test_dream_retirement(self):
        from .dream_genome import compile_genome, proposal
        from .dream_dna import select
        unrelated = '<article id="other"><p>A spider finds a wall.</p></article>'
        study = dict(id="rolling", parts=["Aurora"], title="Escapes from corners",
                     procedure="Yang predicts motion")
        first = compile_genome("", "", [study])
        same = compile_genome(unrelated, "", [study], first)
        self.assertEqual(same["genes"], first["genes"])
        self.assertEqual(len(first["genes"]), 1)
        self.assertNotEqual(first["head"], same["head"])
        retired = compile_genome(unrelated, "", [], same)
        self.assertEqual(retired["genes"], [])
        path = self.path.with_suffix(".json")
        path.write_text(json.dumps(retired))
        self.assertIsNone(proposal("aurora", 0, path))
        retired["genes"] = first["genes"]
        path.write_text(json.dumps(retired))
        with self.assertRaises(ValueError):
            proposal("aurora", 0, path)
        rows = [dict(mask=0)] * 4
        low, high = dict(rms=.1), dict(rms=.2)
        self.assertEqual(select(rows, [high]*3+[low], [high]*4), 0)

    def test_more_dreams(self):
        from .dream_genome import CHALLENGES, compile_genome, express
        from .dream_dna import recipe
        paper = ('<article id="d1"><p>Dreamscape crosswind gusts drag patches '
                 'darkness reverse wall pressure</p></article>')
        genes = compile_genome(paper, "", [])["genes"]
        recipes = [express(dict(gene=g), recipe(0)) for g in genes if g["cue"] in CHALLENGES]
        self.assertEqual(len(recipes), 7)
        self.assertEqual({r["challenge"] for r in recipes}, set(CHALLENGES))

    def test_missing_dream_exposure(self):
        from .dream_dna import select
        first = dict(mask=0, places=2, stalls=1)
        better = dict(first, places=3, challenge="patches")
        rows = [first, better]
        self.assertEqual(select(rows, rows, rows), 0)
        better["exposure"] = dict(passed=False)
        self.assertEqual(select(rows, rows, rows), 0)
        better["exposure"]["passed"] = True
        self.assertEqual(select(rows, rows, rows), 1)
        self.assertEqual(select(rows, rows, rows, fixed=True), 0)
