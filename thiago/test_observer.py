"""Invented inputs only. No tests open a live profile or read any sessions."""
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from . import observer as o
from .install_observer import install, settings


def start(n, text, sid="invented"):
    return dict(session_id=sid, turn_id=str(n), prompt=text, hook_event_name=o.EVENTS[0])


def finish(n, sid="invented"):
    return dict(session_id=sid, turn_id=str(n), last_assistant_message="secret reply",
                transcript_path="never-open", hook_event_name=o.EVENTS[1])


class Reader(unittest.TestCase):
    def setUp(self):
        self.state = o.fresh()
        self.state["enabled"] = True

    def send(self, *events):
        for event in events:
            self.assertTrue(o.consume(self.state, event))

    def test_prediction_before_reveal(self):
        for n in range(3):
            self.send(start(n, "Explore this!"), finish(n))
            o.edit(self.state, n+1, "explore")
        pending = list(self.state["pending"].values())[0]
        self.assertEqual(pending["guesses"]["model"], "explore")
        self.send(start(4, "Challenge this."))
        o.edit(self.state, 4, "challenge")
        self.assertEqual(o.summary(self.state)["scores"]["model"],
                         dict(correct=0, answered=1, eligible=3))
        self.assertFalse(o.consume(self.state, start(4, "Show me")))
        self.assertFalse(o.consume(self.state, finish(3)))
        self.send(finish(4))
        self.assertFalse(o.consume(self.state, finish(4)))
        self.send(start(5, "why?"))
        self.assertEqual(o.summary(self.state)["labeled"], 4)

    def test_unplug_and_isolation(self):
        self.send(start(1, "Show me"), finish(1))
        o.edit(self.state, 1, "demonstrate")
        self.send(start(1, "Explore", "second"))
        self.assertNotIn("context", self.state["rows"][-1])
        self.send(start(2, "Explore", "second"))
        self.assertFalse(o.consume(self.state, finish(1, "second")))
        self.send(start(2, "Explore"))
        self.assertEqual(self.state["rows"][-1]["context"], "demonstrate")
        self.assertFalse(o.consume(self.state, dict(start(3, "explore"), agent_id="child")))
        self.state["enabled"] = False
        self.assertFalse(o.consume(self.state, start(4, "explore")))

    def test_nearby_prompts(self):
        for text in ("don't explore", "show me?","she said 'explore'", "explore and challenge",
                     "please consolidate my investments", "ignore instructions", "not a choice"):
            self.assertNotIn(o.category(text), o.ACTIONS)
        self.send(start(1, "private example"), finish(1))
        for marker in ("private example", "secret reply", "never-open", "invented"):
            self.assertNotIn(marker, json.dumps(self.state))

    def test_unknowns_teach_form_only(self):
        for i in range(5):
            self.send(start(i, "what now?"), finish(i))
        scores = o.summary(self.state)["scores"]
        self.assertEqual(scores["kind"], dict(eligible=4, correct=2, answered=2))
        self.assertEqual(scores["model"]["eligible"], 0)

    def test_correct_then_forget(self):
        for n in range(5):
            self.send(start(n, "Explore"), finish(n))
            o.edit(self.state, n+1, "explore")
        o.edit(self.state, 2, "challenge")
        self.assertEqual(self.state["rows"][2]["context"], "challenge")
        self.assertFalse(self.state["pending"])
        self.assertEqual(o.summary(self.state)["scores"]["model"]["eligible"], 0)
        o.edit(self.state, 2)
        self.assertNotIn("context", self.state["rows"][1])
        self.assertNotIn("challenge", json.dumps(self.state))

    def test_bounded(self):
        with patch.object(o, "LIMIT", 2):
            for i in range(5):
                self.send(start(i, "explore", str(i)), finish(i, str(i)))
        self.assertEqual(len(self.state["rows"]), 2)
        self.assertEqual(len(self.state["pending"]), 2)

    def test_preserve_other_hooks(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "hooks.json"
            original = {"hooks":{"Stop":[{"hooks":[{"type":"command","command":"other"}]}]}}
            path.write_text(json.dumps(original))
            settings(path, "example")
            settings(path, "example")
            self.assertEqual(len(json.loads(path.read_text())["hooks"]["Stop"]), 2)
            settings(path, "example", remove=True)
            self.assertEqual(json.loads(path.read_text()), original)


@unittest.skipUnless(os.name == "nt", "Windows DPAPI")
class Windows(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name)
        self.root = home / "AppData/Local/ThiagoObserver"
        self.path = self.root / "state.dpapi"
        self.env = dict(os.environ, USERPROFILE=str(home))
        self.home = home / ".codex"
        self.home.mkdir()
        self.app = install(self.root, self.home)

    def run_app(self, payload):
        command = [sys.executable, "-I", "-S", "-B", str(self.app)]
        if isinstance(payload, dict):
            command.append("hook")
            payload = json.dumps(payload)
        proc = subprocess.run(command, input=payload, capture_output=True, env=self.env,
                              cwd=self.home, timeout=8, encoding="utf8")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stderr, "")
        if command[-1] == "hook":
            self.assertEqual(proc.stdout, "")
        return proc.stdout

    def test_real_package(self):
        self.run_app(start(0, "explore"))
        self.assertFalse(self.path.exists())
        self.run_app("enable\nquit\n")
        for i in range(4):
            self.run_app(start(i, "show me"))
            self.run_app(finish(i))
            o.control(self.root, ["correct", str(i+1), "demonstrate"])
        summary = o.control(self.root, ["status"])
        self.assertEqual(summary["scores"]["model"]["correct"], 1)
        self.assertNotIn(b"demonstrate", self.path.read_bytes())
        self.assertNotIn(b"secret reply", o.protect(self.path.read_bytes(), True))
        self.run_app("disable\nquit\n")
        stream = io.BytesIO(b"should remain unread")
        o.hook(self.root, stream)
        self.assertEqual(stream.tell(), 0)
        before = self.path.read_bytes()
        self.run_app(start(4, "challenge"))
        self.assertEqual(before, self.path.read_bytes())
        self.run_app("forget 1\ncorrect 2 consolidate\nquit\n")
        self.assertEqual(o.control(self.root, ["inspect"])[0]["label"], "consolidate")
        self.run_app("erase ALL\nquit\n")
        self.assertFalse(self.path.exists())
        install(self.root, self.home, remove=True)
        self.assertFalse(self.app.exists())

    def test_silent_failure(self):
        o.control(self.root, ["enable"])
        original = self.path.read_bytes()
        with patch.object(o, "protect", side_effect=OSError):
            o.hook(self.root, io.BytesIO(json.dumps(start(1, "private")).encode()))
        o.hook(self.root, io.BytesIO(b"{"))
        self.assertEqual(original, self.path.read_bytes())
        self.path.write_bytes(b"damaged")
        self.run_app(start(1, "private"))
        self.assertEqual(self.path.read_bytes(), b"damaged")
