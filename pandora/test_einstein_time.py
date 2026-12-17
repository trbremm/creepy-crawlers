import unittest

from .einstein_time import encode, predict


class EinsteinTime(unittest.TestCase):
    def test_deadline(self):
        for history, expected in [
            ("0 read 1 route", (0, 1)),
            ("0 read 1 read route", (1, 1)),
            ("0 read route 1 read", (0, 1)),
            ("1 read wait route", (1, 1)),
            ("1 read 0 route", (1, 0)),
        ]:
            with self.subTest(history=history):
                result = predict(history.split())
                self.assertEqual((result["current_selector"], result["next_selector"]), expected)

    def test_restart(self):
        for seed in (11, 29, 47):
            self.assertEqual(predict([], seed), predict([], seed))

    def test_invalid(self):
        for history in ("read route", "0 route", "0 read route route", "0 send read route"):
            with self.assertRaises(ValueError):
                encode(history.split())
