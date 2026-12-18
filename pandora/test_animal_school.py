import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from . import animal_school as school
from .animal_hive import ground, hive

LAB = Path(__file__).resolve().parents[1]/"escher/dog"


class AnimalSchool(unittest.TestCase):
    def test_isolation(self):
        for seed in school.SEEDS:
            train, check, exam = school.split(seed)
            self.assertEqual(sorted(train+check+exam), list(range(4096)))
            for tile in school.TILES:
                self.assertEqual([len(set(tile).intersection(ids)) for ids in (train,check,exam)],
                                 [48,8,8])

    def test_malformed_selection(self):
        with patch.object(hive, "consult", return_value="../DOG"):
            with self.assertRaises(ValueError):
                ground("Draw a dog.")

    def test_actions_from_state_only(self):
        score = json.loads((LAB/"scores.json").read_bytes())["runs"][0]
        with tempfile.TemporaryDirectory() as tmp, patch.object(hive,"consult",side_effect=AssertionError), \
                patch.object(school,"camera",side_effect=AssertionError):
            png = Path(tmp)/"cold.png"
            self.assertEqual(school.replay(LAB/"pupil.json", png), score["action_sha256"])
            self.assertEqual(png.read_bytes(), (LAB/"selected.png").read_bytes())

    def test_reject_modified_genome(self):
        pupil = json.loads((LAB/"pupil.json").read_bytes())
        pupil["gene"]["actions"] += 1
        with self.assertRaises(ValueError):
            school.replay_tiles(pupil)

    def test_recorded_decision(self):
        rows = json.loads((LAB/"scores.json").read_bytes())["runs"]
        self.assertEqual([r["seed"] for r in rows], list(school.SEEDS))
        for r in rows:
            self.assertEqual(r["selected"], min(r["validation"], key=r["validation"].get))
            self.assertEqual(r["hidden"]["selected"], r["hidden"][r["selected"]])
            for control in ("newborn","shuffled","shifted","cut"):
                self.assertLess(r["hidden"]["selected"], r["hidden"][control])
