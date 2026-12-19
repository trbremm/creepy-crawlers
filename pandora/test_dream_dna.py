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
            def lesson(name, *flags, research=False):
                path = Path(tmp)/name
                mode = [] if research else ["--no-research"]
                args = parser().parse_args(["dream", "yang", str(path), "--seed", "6141", *mode, *flags])
                self.assertEqual(run(args), 0)
                return json.loads((path/"latest.json").read_bytes())

            first = lesson("auto")
            self.assertEqual(first, lesson("auto", "--verify"))
            from .dream_genome import compile_genome, proposal
            article = '<article id="example"><p>Yang missed a forecast.</p></article>'
            path = Path(tmp)/"genes.json"
            path.write_text(json.dumps(compile_genome(article, "", [])))
            with patch("pandora.dream_genome.proposal", return_value=proposal("yang", 0, path)):
                extra = lesson("extra", research=True)
            with patch("pandora.dream_genome.proposal", side_effect=AssertionError("read new timeline")):
                self.assertEqual(extra, lesson("extra", "--verify", research=True))
            for field in ("training", "trials", "confirmation"):
                self.assertEqual(extra["report"][field][:3], first["report"][field])
            self.assertEqual(extra["report"]["winner"], 3)
            self.assertTrue(extra["report"]["training"][3]["exposed"])
            self.assertEqual(extra["report"]["heldout"][0], first["report"]["heldout"][0])
            self.assertNotEqual(extra["report"]["end"], first["report"]["end"])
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
