"""Check every change in exact snapshot recoverability."""
import unittest
from .address_timeline import timeline


class Deadline(unittest.TestCase):
    def test_exact_snapshot_changes(self):
        self.assertEqual(list(timeline()), [
            (0, "board", 630, 675), (0, "value", 630, 675), (0, "site", 720, 720),
            (12, "board", 546, 633), (24, "board", 396, 555),
            (36, "board", 168, 423), (48, "board", 0, 255),
        ])
