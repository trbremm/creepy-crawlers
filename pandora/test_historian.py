"""Synthetic checks plus an explicit offline archive replay."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

from . import historian as h


class History(unittest.TestCase):
    def setUp(self):
        self.pins = {path: blob for path, blob, _ in h.SOURCES.values()}

    def test_links(self):
        title = "log/2026-12-19/1200-highlife-new.md"
        entries = dict(self.pins)
        for word in ("new", "blind", "private", "thiago", "prompt", "observer"):
            entries[title.replace("new", word)] = "unreviewed"
        result = h.compare("now", entries, self.pins)
        self.assertEqual(len(result["reviewed"]), 3)
        self.assertEqual([x["path"] for x in result["candidates"]], [title])
        self.assertEqual(result["rejected"][0]["source"], "delivery")
        self.assertNotIn("delivery", result["milestones"])

    def test_changed_missing_and_shallow(self):
        entries = dict(self.pins)
        entries[h.SOURCES["raw"][0]] = "new"
        del entries[h.SOURCES["variants"][0]]
        result = h.compare("now", entries, self.pins)
        self.assertEqual([x["later"] for x in result["reviewed"]], ["witness"])
        self.assertEqual(result["gaps"], ["variants", "raw"])
        self.assertFalse(h.compare("now", self.pins, {})["milestones"])

    def test_disabled(self):
        with patch.object(os, "environ", dict(os.environ, PANDORA_HISTORIAN="0")), patch.object(h, "review") as read:
            self.assertEqual(h.attach({"cards": 1}, ".", "now"), {"cards": 1})
            read.assert_not_called()


def replay():
    from spawn.historian import snapshot
    root = Path(__file__).resolve().parents[1]
    for path, blob, anchor in h.SOURCES.values():
        citation, data = snapshot(root, "git", h.BASE, path)
        if not citation["present"] or anchor.lower() not in data.decode().lower():
            raise ValueError(path)
        if hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() != blob:
            raise ValueError("pin mismatch " + path)

    def run(enabled):
        return subprocess.check_output(
            [sys.executable, "-B", "-S", "-m", "pandora", "homeostasis", "review", "--at", h.BASE],
            cwd=root, env=dict(os.environ, PANDORA_HISTORIAN=enabled, PANDORA_GROWTH="0"),
            timeout=180)

    baseline = json.loads(run("0"))
    first = run("1")
    report = json.loads(first)
    history = report.pop("historian")
    check = unittest.TestCase()
    check.assertEqual(report, baseline)
    check.assertEqual(first, run("1"))
    check.assertEqual(history["gaps"], [])
    check.assertEqual(len(history["reviewed"]), 3)
    check.assertEqual(len(history["rejected"]), 1)
    check.assertEqual(len(history["candidates"]), 2)
    print(report["cards"], report["topics"], len(report["review"]),
          [item["path"] for item in history["candidates"]], hashlib.sha256(first).hexdigest())


if __name__ == "__main__":
    replay()
