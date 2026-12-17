"""Same light and motion. Change only availability of the vertical channel."""
from unittest import TestCase
from mendel import lumen
from .seam_births import worker
from .test_spark_ii import packet


class DreamscapePorts(TestCase):
    def test_map_requires_complete_first_reading(self):
        board = lumen.grow(lumen.write())
        p = packet(0)
        p["ports"].pop("accelerometer")
        p["ports"]["acceleration"] = [0, 0]
        with worker("lumen") as call:
            absent = call(board, None, [p])["state"]
            p["ports"]["accelerometer"] = [0, 0, 1]
            present = call(board, None, [p])["state"]
        for state in (absent, present):
            self.assertEqual(state["adaptive"]["sheet"]["ticks"], 1)
        self.assertIsNone(absent["inquiry"]["base"])
        self.assertEqual(present["inquiry"]["base"], [0, 1])
        self.assertEqual(absent["inquiry"]["sites"]["0"]["count"], [0, 0])
        self.assertEqual(present["inquiry"]["sites"]["0"]["count"], [1, 1])
        self.assertEqual(len(absent["alignment"]["pending"]), 0)
        self.assertEqual(len(present["alignment"]["pending"]), 1)
