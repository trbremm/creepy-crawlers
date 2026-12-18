import unittest

from mendel import quill
from .quill_anticipation import WORKER, call


class DelayedNeeds(unittest.TestCase):
    def test_closed(self):
        card = quill.anticipation()
        card["trace"]["answer"] = "seek"
        with self.assertRaises(ValueError):
            quill.validate_anticipation(card)

    def test_teaching_requires_experience(self):
        def run(mirror):
            return call(WORKER, dict(card=quill.anticipation(), weights=[0, 0],
                                     mirror=mirror, seed=9120, mask=3, practice=True))
        first, opposite = run(0), run(1)
        a, b = (s["lessons"][0] for s in (first, opposite))
        self.assertEqual(a["prefix"], b["prefix"])
        self.assertGreater(a["weights"][0], 0)
        self.assertLess(b["weights"][0], 0)
        self.assertEqual(a["weights"][1], 0)
        self.assertEqual(first["weights"], opposite["weights"][::-1])

    def test_fresh_room(self):
        result = call(WORKER, dict(card=quill.anticipation(), weights=[.88,-.88],
                                   mirror=0, seed=9199, mask=6, practice=False))
        self.assertTrue(all(r["pass"] for r in result["live"]))
        for cut in ("off","erase","untrained"):
            self.assertFalse(result[cut][0]["pass"])
            self.assertEqual(result[cut][0]["before"], 0)
        self.assertTrue(all(r["escape"] is not None for r in result["predator"]))
