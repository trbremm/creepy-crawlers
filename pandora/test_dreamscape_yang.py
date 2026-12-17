"""Exercise the regular room boundary in fresh, offline workers."""
import json
import unittest

from mendel import dreamscape, partners
from .dreamscape import health_lines, play, roster


class YangRooms(unittest.TestCase):
    def setUp(self):
        self.board = roster()["yang"]
        self.new = {"yang": self.board}
        self.old = {"yang": partners.yang()}

    def test_genome(self):
        card = dreamscape.yang_card()
        self.assertEqual(self.board, dreamscape.grow_yang(card))
        card["sleep"]["budget"] = 9
        with self.assertRaises(ValueError):
            dreamscape.grow_yang(card)

    def test_rooms(self):
        states, control = {}, {}
        for i in range(6):
            result = play(self.new, states, i, 171217)
            parent = play(self.old, control, i, 171217)
            if i == 1:
                self.assertEqual(play(self.new, json.loads(json.dumps(states)), i, 171217), result)
                upgraded = play(self.new, control, i, 171217)
                self.assertEqual(upgraded["stats"]["yang"]["audit"]["cycle"]["rests"], 1)
                self.assertEqual(upgraded["states"]["yang"]["memory"]["sleep"]["ticks"], 360)
                self.assertEqual(upgraded["stats"]["yang"]["forecast"], parent["stats"]["yang"]["forecast"])
            states, control = result["states"], parent["states"]
            s = states["yang"]["memory"]
            cycle = result["stats"]["yang"]["audit"]["cycle"]
            self.assertEqual(s["sleep"], dict(ticks=180*(i+1), rests=i+1, events=[]))
            self.assertEqual(len(cycle["deep"]), 4)
            self.assertEqual(len(cycle["rem"]), 4)
            ticks = cycle["deep"] + cycle["rem"]
            self.assertEqual(len(set(ticks)), 8)
            self.assertTrue(all(i*180 < t <= (i+1)*180 for t in ticks))
            self.assertTrue(cycle["changed"])
            self.assertIn(f"sleep cycle {i+1}", "\n".join(health_lines(result["stats"])))
            if i == 0:
                self.assertEqual(states["yang"]["sample"], control["yang"]["sample"])
                self.assertNotEqual(s["aster"]["even"], control["yang"]["memory"]["aster"]["even"])
            print(i, [(r["stats"]["yang"]["forecast"], r["stats"]["yang"]["distance"])
                      for r in (result, parent)], flush=True)

    def test_terrain_and_archived(self):
        terrain = play(self.new, {}, 0, 171217, terrain=True)
        self.assertEqual(terrain["states"]["yang"]["memory"]["sleep"]["rests"], 1)
        self.assertEqual(play(self.new, {}, 0, 171217, legacy=True),
                         play(self.old, {}, 0, 171217, legacy=True))
