"""Exercise the actual personal lesson worker and its cold boundary."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from .__main__ import parser
from .dream_dna import run


class PersonalDream(unittest.TestCase):
    def test_choice_replay_and_fixed(self):
        with TemporaryDirectory() as tmp, patch("pandora.dreamscape.plugged_in", return_value=True):
            def lesson(name, *flags):
                path = Path(tmp)/name
                args = parser().parse_args(["dream", "yang", str(path), "--seed", "6141", *flags])
                self.assertEqual(run(args), 0)
                return json.loads((path/"latest.json").read_bytes())

            first = lesson("auto")
            self.assertEqual(first, lesson("auto", "--verify"))
            fixed = lesson("fixed", "--fixed")
            a, b = first["report"], fixed["report"]
            self.assertEqual(a["training"], b["training"])
            self.assertEqual(a["trials"], b["trials"])
            self.assertEqual(a["confirmation"], b["confirmation"])
            self.assertEqual((a["winner"], b["winner"]), (2, 0))
            self.assertNotEqual(a["end"], b["end"])
            self.assertEqual(a["heldout"][0], b["heldout"][0])
            for group in ("trials", "confirmation", "heldout"):
                self.assertEqual(len({r["packets"] for r in a[group]}), 1)
            self.assertEqual(len({a[k][0]["packets"] for k in ("trials","confirmation","heldout")}), 3)
            self.assertEqual(first["states"]["yang"]["tick"], 180)
            self.assertEqual(first["states"]["yang"]["memory"]["sleep"]["rests"], 1)
            with self.assertRaises(ValueError):
                lesson("auto", "--fixed")
            self.assertEqual(lesson("auto")["before"]["memory"], first["states"]["yang"]["memory"])
