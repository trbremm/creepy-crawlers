"""Independent checks for replay costs and silent transfer errors."""
import json
from pathlib import Path
import unittest

from .questions import experiment, fit, replay, data
from .surfaces import NAMES


class Questions(unittest.TestCase):
    def test_audit(self):
        actual = experiment()
        saved = Path(__file__).with_name("questions_audit.json")
        self.assertEqual(json.loads(json.dumps(actual)), json.loads(saved.read_text()))
        self.assertEqual(sum(actual[g]["local"]["total"] for g in NAMES), 482)
        self.assertEqual(actual["pooled"]["local"]["total"], 567)
        self.assertEqual(sum(actual[g]["holdout"]["silent"] for g in NAMES), 3)

    def test_all_named_rows(self):
        for group in NAMES:
            items = list(data(group))
            tree = fit([r for _, _, r in items])
            for _, scene, truth in items:
                self.assertEqual(replay(tree, group, scene)[0], truth)
                self.assertEqual(replay({}, group, scene, fallback=True), (truth, 4))
