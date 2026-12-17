"""Run python -m pandora.test_dreamscape for the original memory boundary."""
import json
import unittest

from mendel import dreamscape
from .dreamscape import play, roster


class Growth(unittest.TestCase):
    def test_capacity(self):
        for name in dreamscape.READERS:
            card = dreamscape.write(name)
            with self.assertRaises(ValueError):
                dreamscape.grow(dict(card, capacity=2**31))

    def test_sleep_genome(self):
        for name in dreamscape.READERS:
            card = dreamscape.sleep_card(name)
            board = dreamscape.grow_sleeper(card)
            self.assertEqual(board["resonance"].pop("summary"), card["summary"])
            self.assertEqual(board, dreamscape.grow(card["parent"]))
            with self.assertRaises(ValueError):
                dreamscape.grow_sleeper(dict(card, summary="foreign"))
            with self.assertRaises(ValueError):
                dreamscape.grow_sleeper(dict(card, heading=90))

    def test_return(self):
        seed = 171217
        original = {name: m.grow(m.write()) for name, m in dreamscape.READERS.items()}
        growing = roster(True)
        states = {}
        for index in range(4):
            run = play(growing, states, index, seed)
            if index < 2:
                self.assertEqual(run, play(original, states, index, seed))
            if index == 3:
                self.assertEqual(run, play(growing, json.loads(json.dumps(states)), index, seed))
            states = run["states"]
            for name, row in run["stats"].items():
                self.assertEqual(row["pending"]+row["history"], 180*(index+1)-1)
                print(index+1, name, row["pending"], row["history"], flush=True)


if __name__ == "__main__":
    unittest.main()
