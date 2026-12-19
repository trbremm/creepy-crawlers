"""Check a drawing change without touching the shipped wall."""
import json
import unittest
from unittest.mock import patch
from xml.etree import ElementTree

from . import cave


def plates():
    return json.loads(cave.generate().split("const cavePlates = ", 1)[1])


class Cave(unittest.TestCase):
    def test_transparent_paintings(self):
        self.assertEqual(cave.generate(), cave.OUT.read_text(encoding="utf8"))
        for key, item in plates().items():
            with self.subTest(scene=key):
                root = ElementTree.fromstring(item["svg"])
                self.assertIsNone(root.find("{*}rect"))
                self.assertEqual(root.find("{*}title").text, item["alt"])
                self.assertTrue(root.findall("{*}g"))

    def test_change_only_spider_layout(self):
        original = plates()
        subject, _, partner, alt = cave.SCENES[9]
        with patch.dict(cave.SCENES, {9: (subject, "compare", partner, alt)}):
            changed = plates()
        self.assertEqual([k for k in original if changed[k] != original[k]], ["9"])
        self.assertEqual(changed["9"]["alt"], original["9"]["alt"])
