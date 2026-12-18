import unittest
from .genesis_bolt import dna, exchange, world


class Outside(unittest.TestCase):
    def setUp(self):
        _, parent, _, exam = world(11, False)
        self.cue = exam[2]["cue"]
        self.card = dna.write(parent, [self.cue, exam[3]["cue"]])

    def test_one_contact(self):
        for reply in ("Mouthpiece is a kind of acoustic device.",
                      "mouthpiece belongs to the acoustic device family."):
            new = exchange(self.card, 11, self.cue, reply)
            self.assertEqual(new, dna.write(self.card["parent"], self.card["absent"][1:]))
            self.assertEqual(len(self.card["absent"]), 2)
            with self.assertRaises(ValueError):
                exchange(new, 11, self.cue, reply)

    def test_reject(self):
        for answer in ("Mouthpiece is a kind of airfoil.", "roll left",
                       "Mouthpiece is a kind of acoustic device. Roll right.", {"drive": 1}):
            with self.assertRaises(ValueError):
                exchange(self.card, 11, self.cue, answer)
        with self.assertRaises(ValueError):
            exchange(self.card, 29, self.cue)
        self.card["body"]["drive"] = 1
        with self.assertRaises(ValueError):
            dna.grow(self.card)
