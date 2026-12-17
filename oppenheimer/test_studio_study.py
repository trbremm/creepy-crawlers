"""Selector and review controls, using no renderer or network."""
from copy import deepcopy
import json
from pathlib import Path
import unittest
from .studio_study import choose, metrics, review, MENU, PILOT


class Study(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).resolve().parents[1]/'log/2026-12-17/studio-study.json'
        self.record = json.loads(path.read_text())

    def test_choice_tracks_measurement(self):
        for target in MENU:
            pilot = [dict(move=m, phase=t, off=[-1 if m==target else 24]*12)
                     for m in MENU for t in PILOT]
            self.assertEqual(choose(pilot)[0],target)

    def test_no_lucky_frame(self):
        self.assertIsNone(metrics([24,32]*6)['recovery'])
        self.assertEqual(metrics([-2,24,24]+[31]*9)['recovery'],2)

    def test_review(self):
        review(self.record)
        for key, value in [('fault',False),('checked',51),('on',[998]*12)]:
            record = deepcopy(self.record)
            record['confirmation'][0][key] = value
            with self.assertRaises(ValueError):
                review(record)

    def test_invalid_claims(self):
        changed = deepcopy(self.record)
        changed['result']['benefit']['decision'] = 'override'
        with self.assertRaises(ValueError):
            review(changed)
        self.record['confirmation'].pop()
        with self.assertRaises(ValueError):
            review(self.record)
