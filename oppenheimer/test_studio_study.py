"""Selector and review controls, using no renderer or network."""
from copy import deepcopy
import json
from pathlib import Path
import unittest
from .studio_study import choose, metrics, review, MENU, PILOT, CLOCK, next_plan, verdict, chain, verify_poses


class Study(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).resolve().parents[1]/'oppenheimer/results/studio-study.json'
        self.record = json.loads(path.read_text())

    def test_pose_drift_with_identical_gaps(self):
        verify_poses(self.record)
        self.record["pilot"][0]["pose_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "pose mismatch"):
            verify_poses(self.record)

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

    def test_follow_up_depends_on_tie(self):
        def execute(follow=False, prior=None):
            if follow:
                self.assertIs(prior, self.record)
                return 'next study'
            return self.record

        self.assertIn('clock', chain(execute))
        self.assertEqual(next_plan(self.record), CLOCK)
        # Lower the error of a non-selected arm. The original winner
        # stays put, but a three-way tie no longer warrants a follow-up.
        case = self.record['pilot'][-1]
        case['off'] = [case['off'][0]] + [24]*11
        case['off_stats'] = metrics(case['off'])
        self.record['result'] = verdict(self.record['pilot'], self.record['confirmation'])
        self.assertIsNone(next_plan(self.record))
        self.assertNotIn("clock", chain(execute))

    def test_clock_winner_survives_menu_reversal(self):
        folder = Path(__file__).resolve().parents[1]/'oppenheimer/results'
        clock = json.loads((folder/'studio-clock.json').read_text())
        review(clock, CLOCK)
        menu, phases, fresh = CLOCK
        winner, scores = choose(clock['pilot'], (menu[::-1],phases,fresh))
        self.assertEqual(list(winner), clock['result']['selected'])
        self.assertEqual(scores.count(max(scores)), 1)
        clock['confirmation'][0]['fault'] = False
        with self.assertRaises(ValueError):
            review(clock, CLOCK)
