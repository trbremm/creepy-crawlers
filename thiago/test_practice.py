"""Disposable profiles and invented answers only."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from oppenheimer.thiago import CounterModel
from .practice import ACTIONS, CARDS, MOVES, Practice, advice, forecast, request, tk


def trial(path, *, reverse=False, shift=0, cut=False, domain=False):
    request(path, "enable")
    pooled = CounterModel(True)
    options = ACTIONS[::-1] if reverse else ACTIONS
    counts = [0, 0, 0, 0, 0, 0]
    for key, (context, subject, _) in CARDS.items():
        alternate = advice(request(path, "inspect")["events"], subject, by_subject=True)
        guess = forecast(path, key, options)["suggestion"]
        other = pooled.predict(context, options)
        index = int(key[1] if domain else context[1]) - 1
        chosen = ACTIONS[(index + shift) % 4]
        for i, prediction in enumerate((guess, other, alternate["suggestion"])):
            counts[2*i] += prediction == chosen
            counts[2*i+1] += prediction is not None
        if not cut:
            request(path, "choose", key, chosen)
            pooled.observe(context, chosen)
    return counts


class Teaching(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "invented.sqlite3"

    def test_controls(self):
        self.assertEqual(len(CARDS), 16)
        for n, opts in enumerate(({}, {"reverse": True}, {"shift": 1},
                                  {"cut": True}, {"domain": True})):
            scores = trial(self.path.with_name(f"trial{n}"), **opts)
            self.assertEqual(scores[:2], [8, 8] if n < 3 else [0, 0])
            self.assertEqual(scores[2], 0)
            self.assertEqual(scores[4:], [8, 8] if n == 4 else [0, 0])

    def test_restart_and_edit(self):
        p = self.path
        with self.assertRaises(ValueError):
            forecast(p, "n11")
        self.assertFalse(p.exists())
        request(p, "enable")
        for k in ("n11", "n41"):
            self.assertIsNone(forecast(p, k)["suggestion"])
            request(p, "choose", k, "challenge")
        code = ("from thiago.practice import forecast; from pathlib import Path; import sys; "
                "assert forecast(Path(sys.argv[1]), 'n31')['suggestion']=='challenge'")
        subprocess.run([sys.executable, "-B", "-S", "-c", code, str(p)], check=True)
        request(p, "correct", "n11", "explore")
        history = request(p, "inspect")["events"]
        self.assertEqual(len(history), 2)
        self.assertTrue(all(e["forecast"] is None for e in history))
        self.assertIsNone(advice(history, "c1")["suggestion"])
        request(p, "disable")
        with self.assertRaises(ValueError):
            forecast(p, "n31")
        request(p, "forget", "n11")
        self.assertEqual(len(request(p, "inspect")["events"]), 1)
        request(p, "erase", "ALL")
        self.assertEqual(request(p, "inspect"), dict(enabled=False, events=[]))

    def test_window(self):
        if sys.platform != "win32":
            self.skipTest("Windows desktop control test")
        root = tk.Tk()
        root.withdraw()
        self.addCleanup(root.destroy)
        ui = Practice(root, self.path)
        def click(title):
            next(w for w in ui.panel.winfo_children() if isinstance(w, tk.Button)
                 and w.cget("text").startswith(title)).invoke()
        self.assertFalse(self.path.exists())
        click("Enable")
        click("Practice")
        click("Something else")
        self.assertEqual(request(self.path, "inspect")["events"][0]["id"], "n22")
        click("Back")
        click("Practice")
        for index in range(16):
            text = " ".join(w.cget("text") for w in ui.panel.winfo_children())
            self.assertNotIn("My guess", text)
            click(MOVES["challenge"])
            click("Next dilemma")
        click("Back")
        click("Ask")
        click("A surprising")
        self.assertTrue(any(w.cget("text") == MOVES["challenge"] for w in ui.panel.winfo_children()))
        click("Back")
        click("Ask by subject")
        click("A walker")
        self.assertTrue(any(w.cget("text") == MOVES["challenge"] for w in ui.panel.winfo_children()))
        click("Back")
        click("Review")
        click("Change to explore")
        click("Disable")
        with patch("thiago.practice.messagebox.askyesno", return_value=True):
            click("Erase")
        self.assertEqual(request(self.path, "inspect")["events"], [])
