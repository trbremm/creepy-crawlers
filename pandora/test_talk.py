"""Talking organ genome and its offline life (thread "See if interference makes the Spheros invent language")."""
import unittest
from mendel import talk
from pandora import talk_air


class TalkGenome(unittest.TestCase):
    def test_grows_and_reads_back(self):
        for founder in ("spark", "yang"):
            card = talk.write(founder)
            self.assertEqual(talk.say_back(talk.grow(card)), card)

    def test_refuses_unknown_words_and_ranges(self):
        card = talk.write("spark")
        for bad in (dict(card, answer=1), dict(card, pitches=9), dict(card, eta_voice=-1), dict(card, own_copy=1),
                    dict(card, founder="bolt"), dict(card, format="talk-organ-v0")):
            with self.assertRaises(ValueError):
                talk.grow(bad)

    def test_offline_restart_is_exact(self):
        _, boards = talk_air.boards(1, True)
        whole = talk_air.node(boards, seed=1, channel="air", rounds=120)
        split = talk_air.node(boards, seed=1, channel="air", rounds=120, restartAt=60)
        self.assertEqual(whole["final"], split["final"])
        self.assertEqual(whole["learned"], [120, 120])


if __name__ == "__main__":
    unittest.main()
