import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from spawn import director as d
from spawn.check_selection import compare


class Director(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        context = patch.multiple(d, ROOT=self.root, BOOK=self.root/"book")
        context.start()
        self.addCleanup(context.stop)
        (self.root/"source").write_text("first")
        (self.root/"output").write_text("result")
        self.q = dict(id="test", project="one", question="why?", why="surprise",
                      method="compare", prediction="yes", rival="no", stop="one",
                      decision="check", cost="probe", value="decides", ready=True,
                      evidence=["source"])
        self.a = dict(id="answer", answers="test", project="one", observed="private",
                      outcome="refuted", decision="stop", limits="one run", reopen="change",
                      transfer="compare downstream", evidence=["output"])

    def test_choice(self):
        d.record(self.q)
        d.record(dict(self.q, id="study", cost="study"))
        d.record(dict(self.q, id="cheap", cost="read", value="explores"))
        d.record(dict(self.q, id="blocked", ready=False, value="blocks"))
        self.assertEqual(d.survey("one")["next"]["id"], "test")
        self.assertEqual(d.survey("one", ceiling="read")["next"]["id"], "cheap")
        d.record(self.a)
        self.assertEqual(d.survey("one")["next"]["id"], "study")
        self.assertEqual(len(d.survey("one")["review"]), 1)

    def test_scope_and_staleness(self):
        d.record(self.q)
        with self.assertRaises(ValueError):
            d.record(dict(self.a, project="two"))
        d.record(self.a)
        self.assertEqual(d.methods(["two"], ""), [])
        self.assertEqual(d.methods(["one"], "downstream"),
                         [dict(project="one", id="answer", method="compare downstream")])
        self.assertIsNone(d.survey("one")["next"])
        (self.root/"source").write_text("changed")
        (self.root/"output").unlink()
        self.assertEqual(d.survey("one")["review"][0]["changed"], ["output","source"])
        self.assertEqual(d.methods(["one"], ""), [])

    def test_lookup(self):
        d.record(self.q)
        d.record(self.a)
        self.assertEqual(d.lookup(["two"], "downstream"), [])
        self.assertEqual(d.lookup(["one"], "private"), [])
        self.assertEqual(d.lookup(["one"], "surprise"), [])
        self.assertEqual(d.lookup(["one"], "handoff"), [
            dict(project="one", id="answer", method="compare downstream", outcome="refuted")])
        (self.root/"source").write_text("different")
        self.assertEqual(d.lookup(["one"], "downstream"), [])

    def test_lookup_source_coverage_and_stale_fallback(self):
        for key in ["a-one", "a-two", "b-one", "c-one"]:
            (self.root/key).write_text("ok")
            d.record(dict(self.q, id=key+"-q"))
            d.record(dict(self.a, id=key, answers=key+"-q", evidence=[key],
                          transfer="cost" if key != "b-one" else "backup"))
        (self.root/"a-one").unlink()
        self.assertEqual([r["id"] for r in d.lookup(["one"], "cost", 1)], ["a-two"])
        hits = d.lookup(["one"], "cost", sources=["a", "b", "missing"])
        self.assertEqual([r["id"] for r in hits], ["a-two", "b-one"])
        self.assertEqual(hits[1]["match"], "source only")
        with self.assertRaises(ValueError):
            d.lookup(["one"], "query", 0)

    def test_distinct_after_verification_unless_sources_requested(self):
        for key in ["a", "b", "c", "d"]:
            (self.root/key).write_text("ok")
            d.record(dict(self.q, id=key+"-q"))
            d.record(dict(self.a, id=key, answers=key+"-q", evidence=[key],
                          transfer="cost" if key != "d" else "cost tradeoff"))
        (self.root/"a").unlink()
        with patch.object(d, "fingerprint", wraps=d.fingerprint) as check:
            hits = d.lookup(["one"], "cost")
            self.assertEqual([r["id"] for r in hits], ["b", "d"])
            self.assertNotIn(unittest.mock.call("c"), check.call_args_list)
        hits = d.lookup(["one"], "cost", sources=["b", "c"])
        self.assertEqual([r["id"] for r in hits], ["b", "c"])

    def test_batch_reads_once_but_rechecks_evidence(self):
        d.record(self.q)
        d.record(self.a)
        def queries():
            yield "downstream"
            (self.root/"source").write_text("changed")
            yield "downstream"
        with patch.object(d, "read_book", wraps=d.read_book) as read:
            first, second = d.lookup_many(["one"], queries())
            read.assert_called_once_with()
        self.assertEqual(first[0]["id"], "answer")
        self.assertEqual(second, [])
        d.record(dict(self.q, id="new"))
        d.record(dict(self.a, id="fresh", answers="new"))
        self.assertEqual(d.lookup_many(["one"], ["downstream"])[0][0]["id"], "fresh")

    def test_record_safeguards(self):
        for bad in (dict(id="../test"), dict(evidence=["../outside"]), dict(cost="free"),
                    dict(ready="no"), dict(method=""), dict(transfer="untested")):
            with self.assertRaises(ValueError):
                d.record(self.q | bad)
        d.record(self.q)
        with self.assertRaises(ValueError):
            d.record(self.q)
        d.record(dict(self.q, replaces="test", id="revision"))
        self.assertEqual(d.survey("one")["next"]["id"], "revision")
        self.assertEqual(d.survey("one")["alternatives"], [])

    def test_real_consumer(self):
        rows = compare()
        self.assertEqual([r["builder_calls"] for r in rows], [0,1,1])
        self.assertEqual([r["drive_mps"] for r in rows], ["18/25","18/25","-18/25"])
