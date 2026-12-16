import unittest

from . import probe


class VoiceProbe(unittest.TestCase):
    def test_alignment_and_cut(self):
        for founder in ("spark", "yang"):
            for channel in range(8):
                with self.subTest(founder=founder, channel=channel):
                    runs = probe(founder, channel)["runs"]
                    self.assertEqual(len(runs["intact"]), 5)
                    for tap in runs["intact"]:
                        self.assertGreater(min(tap["sitePeaks"]), 0)
                    for tap in runs["split"]:
                        self.assertEqual(tap["hops"], [None, None])
                        self.assertEqual(tap["sitePeaks"], [0, 0])
                        self.assertIsNone(tap["first"])
                    horizontal = runs["intact"][2]
                    if channel == 0:
                        self.assertEqual(horizontal["hops"], [9, 9])
                        self.assertIsNone(horizontal["first"])
                        self.assertGreater(horizontal["sitePeaks"][0], .04)
                    if channel in (2, 6):
                        self.assertEqual(horizontal["first"], 3)
                        self.assertAlmostEqual(horizontal["peak"],
                                               -.03555654 if channel == 2 else .03555654)

    def test_invalid_input(self):
        for channel in (-1, 8, True):
            with self.assertRaises(ValueError):
                probe("spark", channel)
        with self.assertRaises(ValueError):
            probe("unknown", 0)
