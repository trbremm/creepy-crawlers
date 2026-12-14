import io
import unittest
from contextlib import redirect_stdout
from itertools import product
from unittest.mock import patch

import ferry


class FerryTests(unittest.TestCase):
    def test_all_boards(self):
        for n in (5, 7, 8):
            # Flips commute, and a double tap cancels. Enumerate subsets
            # independently of the game's queue and tuple-based strikes.
            masks = [(1 << i) | (1 << ((i+1) % n)) | (1 << ((i-1) % n)) for i in range(n)]
            distances = {}
            for taps in product((0, 1), repeat=n):
                dark = 0
                for tap, mask in zip(taps, masks):
                    if tap:
                        dark ^= mask
                distances[dark] = min(sum(taps), distances.get(dark, n))
            for board in product((False, True), repeat=n):
                dark = sum(1 << i for i, lit in enumerate(board) if not lit)
                path = ferry.solve(board)
                self.assertEqual(len(path), distances[dark])
                state = board
                for i in path:
                    state = ferry.strike(state, i)
                self.assertTrue(all(state))
                row, labels = ferry.draw(board).splitlines()
                for i in range(n):
                    self.assertEqual(labels[4*i+1], str(i+1))
                    self.assertEqual(row[4*i+1], "*" if board[i] else ".")
                    flipped = ferry.strike(board, i)
                    self.assertEqual(sum(1 << j for j, lit in enumerate(flipped) if not lit),
                                     dark ^ masks[i])

    def test_voyage(self):
        commands = ["0", "?", "h", "5", "u", "3", "r",
                    "1", "4", "2", "3", "7", "1", "3", "6", "7", "y", "q"]
        log = io.StringIO()
        with patch("builtins.input", side_effect=commands), redirect_stdout(log):
            ferry.main()
        self.assertIn("Three crossings in 9 taps", log.getvalue())
        self.assertIn("midnight crossing", log.getvalue())
        self.assertIn("glowworm", log.getvalue())


if __name__ == "__main__":
    unittest.main()
