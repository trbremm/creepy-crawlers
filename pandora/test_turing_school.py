import json
import unittest

from mendel import turing
from . import turing_school as school


class TuringTests(unittest.TestCase):
    def test_validation(self):
        with self.assertRaises(ValueError):
            turing.grow(dict(turing.write(), answers=[1]))
        board = turing.grow(turing.write())
        board["taps"].reverse()
        with self.assertRaises(ValueError):
            school.worker(board, [])

    def test_separation(self):
        train = school.curriculum(11)
        exam = school.exam()
        self.assertTrue(all("target" not in t for t in exam))
        self.assertTrue({w for t in train for w in t["words"]}.isdisjoint(
            w for t in exam for w in t["words"]))
        for t in exam:
            lo = t["depths"].index(min(t["depths"]))
            self.assertEqual(school.reference(t)[lo], [True, True])

    def test_live_and_fixed(self):
        tests = school.exam()
        for seed in school.SEEDS:
            pupil = json.loads((school.SCHOOL / f"{seed}.json").read_bytes())
            board = turing.grow(pupil["genome"])
            jobs = [dict(saved=pupil["state"], trials=tests, cut=cut)
                    for cut in ({}, {"fixed": True})]
            live, fixed = school.worker(board, jobs)
            self.assertEqual(school.digest(live["rows"]), pupil["exam_digest"])
            self.assertEqual(school.score(tests, live["rows"])["correct"], 72)
            self.assertEqual(school.score(tests, fixed["rows"])["correct"], 48)
            self.assertEqual(pupil["scores"]["forget"]["matrix"][2], [0, 24, 0])
            self.assertEqual(pupil["scores"]["swap"]["deep"], 0)

    def test_indistinguishable(self):
        for side in (0, 1):
            rows = school.demo(side=side)
            self.assertEqual(rows["cap"], rows["stuck"])
            self.assertEqual(rows["cap"]["delivered"], side)
            self.assertEqual(rows["gap"]["readings"], [False, True])
            self.assertEqual(rows["clear"]["report"], "insufficient")

    def test_replay(self):
        school.verify(school.SCHOOL)
