import unittest
from itertools import permutations
from unittest.mock import patch

from mirror.transfer import NAMES, block, catalog, counts, registry
from pandora.ego import plan
from pandora.levels import levels


class Transfer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = catalog()
        cls.index = registry(cls.entries)

    def test_baseline_and_reversal(self):
        rows = list(block(self.index, "claim trace noise", (0, 1, 2), "last"))
        for row in rows:
            case = levels(self.entries, "check", row["bits"], screen=True)["case"]
            case.pop("bits")
            self.assertEqual(row["case"], case)
        self.assertEqual(counts(rows), (8, 5, 3, 2, 0, 10, 7, 7, 8))
        reverse = list(block(self.index, "claim trace noise", (2, 1, 0), "last"))
        self.assertEqual(counts(reverse)[-2:], (9, 8))

    def test_price_two_against_live_policy(self):
        for placement in ("last", "first"):
            total = []
            for group in NAMES:
                for order in permutations(range(3)):
                    for row in block(self.index, group, order, placement):
                        # Inject only the recorded reads. Retain the live volume and reference.
                        with patch("pandora.levels.compare", return_value=row["case"]):
                            result = plan(self.entries, "check", row["bits"], 2)
                        self.assertEqual(result["checks"], int(row["read"]))
                        self.assertEqual("mismatches" in result, row["read"])
                        if row["read"]:
                            self.assertTrue(result["mismatches"])
                        total.append(row)
            self.assertEqual(counts(total)[-4:], (184, 124, 117, 144) if placement == "last"
                             else (162, 124, 115, 144))

    def test_bad_order(self):
        with self.assertRaisesRegex(ValueError, "distinct binary"):
            list(block(self.index, NAMES[0], (0, 0, 1), "last"))
