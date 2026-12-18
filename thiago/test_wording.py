"""Synthetic Project Erasure controls. Never open an owner's profile."""
import json
import os
import unittest
import zipfile

from . import test_observer

from . import observer as o, wording as w, reference_words
from .test_observer import start, finish

EXAMPLES = ("let me see the map", "let me see the trail", "could we watch the map")
NEW = "could we watch the trail"


class Wording(unittest.TestCase):
    def setUp(self):
        self.state = o.fresh()
        self.state["enabled"] = True

    def teach(self, text, label="demonstrate"):
        return w.teach(self.state, w.encode(self.state, text), label)

    def read(self, text):
        return w.read(self.state, w.encode(self.state, text))

    def test_combine_and_cut_each(self):
        for label in o.ACTIONS:
            for cut in (1, 2, 3):
                self.setUp()
                for phrase in EXAMPLES:
                    self.teach(phrase, label)
                self.assertEqual(self.read(NEW), dict(method="combination", suggestion=label,
                                                      evidence=[1, 2, 3]))
                w.unlearn(self.state, cut)
                self.assertIsNone(self.read(NEW))

    def test_no_default_or_nearby_vote(self):
        for action, phrases in reference_words.PHRASES.items():
            for phrase in phrases:
                self.assertEqual(reference_words.category(phrase), action)
                self.assertIsNone(self.read(phrase))
                self.assertNotIn(o.category(phrase), o.ACTIONS)
        for phrase in EXAMPLES:
            self.teach(phrase)
        for text in ("don't " + NEW, NEW+"?", '"'+NEW+'"', NEW+" and erase", "watch the rain"):
            self.assertIsNone(self.read(text))
        self.assertEqual(reference_words.category(NEW), "other")

    def test_unequal_spans(self):
        for phrase in ("trace the pulse", "trace the turning wave", "could you follow the pulse"):
            self.teach(phrase, "explore")
        self.assertEqual(self.read("could you follow the turning wave")["suggestion"], "explore")
        self.assertIsNone(self.read("could you follow the falling wave"))

    def test_counterexample_and_conflict(self):
        # A noncompositional exception defeats an apparently complete rectangle.
        for phrase in EXAMPLES:
            self.teach(phrase)
        self.assertEqual(self.read(NEW)["suggestion"], "demonstrate")
        number = self.teach(NEW, "other")
        self.assertIsNone(self.read(NEW)["suggestion"])
        w.relabel(self.state, number, "explore")
        self.assertEqual(self.read(NEW)["suggestion"], "explore")
        self.teach(NEW, "challenge")
        self.assertEqual(self.read(NEW)["method"], "conflict")
        w.relabel(self.state, 2, "challenge")
        w.unlearn(self.state, 4)
        w.unlearn(self.state, 5)
        self.assertEqual(self.read(NEW)["method"], "conflict")

    def test_hook_and_private_features(self):
        for phrase in EXAMPLES:
            self.teach(phrase)
        for i in range(4):
            o.consume(self.state, start(i, NEW))
            o.consume(self.state, finish(i))
            row = self.state["rows"][-1]
            self.assertNotIn("codes", row)
            self.assertEqual(row["reading"]["suggestion"], "demonstrate")
        self.assertEqual(o.summary(self.state)["labeled"], 0)
        self.assertEqual(len(self.state["examples"]), 3)
        self.assertNotIn("trail", json.dumps(self.state))
        self.assertNotEqual(w.encode(self.state, NEW), w.encode(o.fresh(), NEW))
        w.unlearn(self.state, 1)
        self.assertTrue(all("reading" not in r for r in self.state["rows"]))

    def test_buffer_retention_and_unicode(self):
        self.state["buffer"] = True
        for i in range(30):
            o.consume(self.state, start(i, "invented"))
        self.assertEqual(sum("codes" in row for row in self.state["rows"]), 24)
        self.assertFalse(w.encode(self.state, "word " * 25))
        self.teach("Vejamos o gráfico!", "explore")
        self.assertEqual(self.read("VEJAMOS  O GRA\u0301FICO.")["suggestion"], "explore")
        with self.assertRaises(ValueError):
            self.teach("Vejamos o gráfico!", "explore")
        self.state["enabled"] = False
        with self.assertRaises(ValueError):
            self.teach("anything")


@unittest.skipUnless(os.name == "nt", "Windows DPAPI")
class Packaged(unittest.TestCase):
    setUp = test_observer.Windows.setUp
    run_app = test_observer.Windows.run_app

    def test_upgrade(self):
        from unittest.mock import patch
        from .install_observer import archive, install
        old = o.fresh()
        old.update(version=1, enabled=True)
        o.consume(old, start(1, "show me"))
        old["rows"][0]["label"] = "demonstrate"
        o.consume(old, finish(1))
        o.save(self.path, old)
        before = self.path.read_bytes()
        new = archive() + b"synthetic version"
        with patch("thiago.install_observer.archive", return_value=new):
            app = install(self.root, self.home, upgrade=True)
            self.assertEqual(install(self.root, self.home, upgrade=True), app)
        self.assertEqual(before, self.path.read_bytes())
        cfg = (self.home / "hooks.json").read_text()
        self.assertEqual(cfg.count(app.name), 2)
        self.assertNotIn(self.app.name, cfg)
        state = o.load(self.path)
        self.assertFalse(state["pending"])
        self.assertEqual(o.summary(state)["labeled"], 0)
        self.assertEqual(o.summary(state)["legacy"], 1)

    def test_fresh_process(self):
        with zipfile.ZipFile(self.app) as app:
            self.assertNotIn("thiago/reference_words.py", app.namelist())
            self.assertNotIn(b"PHRASES", app.read("thiago/observer.py"))
        self.run_app("enable\n"+"".join("teach demonstrate\n"+p+"\n" for p in EXAMPLES)+"quit\n")
        self.run_app(start(1, NEW))
        self.run_app(finish(1))
        data = o.control(self.root, ["recent"])
        self.assertEqual(data[0]["reading"]["method"], "combination")
        self.assertNotIn("codes", json.dumps(data))
        self.assertNotIn(b"trail", o.protect(self.path.read_bytes(), True))
        self.run_app("unlearn 1\nquit\n")
        self.assertIn("No supported", self.run_app("try\n"+NEW+"\nquit\n"))

    def test_review_and_delete(self):
        self.run_app("enable\nbuffer on\nquit\n")
        self.run_app(start(1, NEW))
        self.run_app(start(2, "unrelated"))
        self.run_app("learn 1 challenge\nbuffer off\nquit\n")
        self.assertIn("challenge", self.run_app("try\n"+NEW+"\nquit\n").split("thiago>")[1])
        self.assertNotIn("codes", json.dumps(o.control(self.root, ["inspect"])))
        self.assertFalse(any(r["teachable"] for r in o.control(self.root, ["inspect"])))
        self.run_app("disable\nquit\n")
        with self.assertRaises(ValueError):
            o.control(self.root, ["correct", "1", "explore"])
        self.run_app("enable\ncorrect 1 explore\nquit\n")
        self.assertEqual(o.control(self.root, ["try"], NEW)["suggestion"], "explore")
        self.run_app("forget 1\nquit\n")
        self.assertEqual(o.control(self.root, ["examples"]), [])
        self.run_app("erase ALL\nquit\n")
        self.assertFalse(self.path.exists())
