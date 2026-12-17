import json
import unittest

from mendel import cajal
from pandora import cajal_school as lab


class CajalSchool(unittest.TestCase):
    def test_development(self):
        gene = cajal.write()
        board = cajal.grow(gene)
        self.assertEqual(cajal.say_back(board), gene)
        self.assertEqual(len(board["contacts"]), 10)
        with self.assertRaises(ValueError):
            cajal.grow(dict(gene, answer=1))
        board["contacts"][0]["normal"] *= -1
        with self.assertRaises(ValueError):
            lab.worker(board, [])

    def test_restart_and_blind_exam(self):
        board = cajal.grow(cajal.write())
        trials = lab.panel(11, 24)
        whole, half = lab.worker(board, [dict(trials=t, teach=True)
                                         for t in (trials, trials[:12])])
        resume, exam, inverse = lab.worker(board, [
            dict(trials=trials[12:], saved=half["state"], teach=True),
            dict(trials=trials[12:], saved=half["state"]),
            dict(trials=trials[12:], saved=half["state"], invert=True)])
        self.assertEqual(whole["state"], resume["state"])
        self.assertEqual(whole["rows"][12:], resume["rows"])
        self.assertEqual(exam["rows"], inverse["rows"])
        self.assertEqual(exam["correct"] + inverse["correct"], 12)
        for bank in ("probe", "report"):
            self.assertEqual(exam["state"][bank], half["state"][bank])

    def test_silence(self):
        normal = lab.bench(29, [0, 2])
        crossed = lab.bench(29, [2, 0])
        self.assertEqual(normal["requested"], crossed["requested"])
        self.assertGreater(normal["specimens"]["intact"]["p_intact"], .9)
        self.assertLess(normal["specimens"]["severed"]["p_intact"], .1)
        for specimen in crossed["specimens"].values():
            self.assertAlmostEqual(specimen["voltage"], 0)

    def test_evidence(self):
        for seed in lab.SEEDS:
            pupil = json.loads((lab.ROOT / "cajal/school" / f"{seed}.json").read_bytes())
            arms = pupil["exam"]
            self.assertEqual(arms["learned"]["transcript"], lab.digest(pupil["reports"]))
            self.assertEqual(arms["learned"], arms["restored"])
            self.assertEqual(arms["no_writes"], arms["erased"])
            self.assertEqual(arms["erase_report"]["right"], arms["learned"]["right"])
            self.assertGreaterEqual(arms["learned"]["correct"], .8 * lab.EXAM)
            self.assertLess(arms["swapped_school"]["right"], .2 * lab.EXAM)
            self.assertLess(arms["erase_report"]["correct"], .65 * lab.EXAM)
