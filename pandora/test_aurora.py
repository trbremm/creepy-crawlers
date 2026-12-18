"""Aurora's inheritance and cold restart with no model or device."""
import unittest
from mendel import aurora
from .dreamscape import roster, play


class Aurora(unittest.TestCase):
    def test_card(self):
        card = aurora.write()
        self.assertIn("trail", aurora.grow(card))
        for bad in (dict(card, heading=1), dict(card, trail={}), dict(card, parent={})):
            with self.assertRaises(ValueError):
                aurora.grow(bad)

    def test_isolation(self):
        self.assertEqual(set(roster(include_aurora=True, include_lumen=True)), {"aurora", "lumen"})
        for key in ("growing", "together", "telemetry"):
            with self.assertRaises(ValueError):
                roster(include_aurora=True, **{key: True})
        with self.assertRaises(ValueError):
            play(roster(include_aurora=True), {}, 0, 1, legacy=True)

    def test_rest(self):
        boards = roster(include_aurora=True)
        a = play(boards, {}, 0, 4960, terrain=True)
        state = a["states"]
        b = play(boards, state, 1, 4960, terrain=True)
        self.assertEqual(b, play(boards, state, 1, 4960, terrain=True))
        trail = b["states"]["aurora"]["memory"]["trail"]
        self.assertEqual(trail["ticks"], 360)
        self.assertGreater(len(trail["sites"]), 1)
        self.assertLessEqual(len(trail["sites"]), boards["aurora"]["inquiry"]["side"]**2)
        self.assertTrue(b["stats"]["aurora"]["audit"]["changed"]["trail.sites"])
