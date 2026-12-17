import json
import unittest

from mendel import darwin
from . import darwin_school as lab


class Darwin(unittest.TestCase):
    def test_validation(self):
        with self.assertRaises(ValueError):
            darwin.grow(dict(darwin.write(), policy=[1]))
        with self.assertRaises(ValueError):
            darwin.specimen(8, 0, 2, False)
        board = darwin.grow(darwin.write())
        board["motors"].reverse()
        with self.assertRaises(ValueError):
            lab.run(board, [])

    def test_interaction(self):
        # Same silent start. Flip 2 restores C alone or both ends.
        self.assertEqual(darwin.specimen(6, 6, 2, False), [5, 7, 1, 4])
        self.assertEqual(darwin.specimen(7, 7, 2, False), [7, 5, 2, 2])

    def test_restart_and_transfer(self):
        for seed in lab.SEEDS:
            pupil = json.loads((lab.ROOT / f"council/darwin/{seed}.json").read_bytes())
            board = darwin.grow(pupil["genome"])
            exam = lab.panel(seed+40000, 8, True)
            self.assertEqual(lab.digest(exam), pupil["panels"][0])
            self.assertEqual(pupil["checkpoint"]["rounds"], 6400)
            live, wrong = lab.run(board, [dict(saved=pupil["checkpoint"], trials=exam,
                                               cut=dict(reverse=r)) for r in (False, True)])
            self.assertEqual(live["rows"], pupil["traces"]["live"])
            self.assertEqual(wrong["rows"], pupil["traces"]["mismatch"])
            for w, row, other in zip(exam, live["rows"], wrong["rows"], strict=True):
                before, first, _, back, edit, _, ok = row
                self.assertEqual(ok, 1)
                self.assertEqual(first < 3, before == 0)
                self.assertEqual(first, other[1])
                if first < 3:
                    self.assertIn(first, (1, 2))
                    self.assertEqual(back, before)
                self.assertEqual(lab.assess(w, other[4])[1], int(bool(edit)))
