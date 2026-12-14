"""Audit the bounded memory search against independent finite and neural examples."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
import json
from pathlib import Path
import unittest

from .history import errors, load_table, minimum, separators
from .relay_history import LEVELS, READERS, decide, study

BITS = (0, 1)
RESULTS = Path(__file__).with_name("results")


def words(depth):
    return [w for d in range(1, depth+1) for w in product(BITS, repeat=d)]


class Memory(unittest.TestCase):
    def test_all_binary_depth_two(self):
        # Independent enumeration, reset state 0, entries (successor, output).
        cost = {}
        for n in (1, 2, 3):
            for table in product(product(range(n), BITS), repeat=2*n):
                answers = []
                for word in words(2):
                    state = 0
                    for x in word:
                        state, y = table[2*state+x]
                    answers.append(y)
                cost.setdefault(tuple(answers), n)
                if len(cost) == 64:
                    break
        self.assertEqual(len(cost), 64)
        for outputs, size in cost.items():
            samples = dict(zip(words(2), outputs, strict=True))
            m = minimum(BITS, samples)
            self.assertEqual(len(m.representatives), size)
            for vertex in (m.first, m.last):
                self.assertFalse(list(errors(vertex, samples)))
            self.assertEqual(len(list(separators(BITS, samples, m.representatives))),
                             size*(size-1)//2)

    def test_parity_and_incomplete_tree(self):
        samples = {w: sum(w) % 2 for w in words(8)}
        m = minimum(BITS, samples)
        self.assertEqual((m.slots, len(m.representatives)), (7, 2))
        self.assertFalse(list(errors(m.first, samples)))
        del samples[(0, 1)]
        with self.assertRaises(ValueError):
            minimum(BITS, samples)

    def test_clock_is_not_free(self):
        samples = {w: int(len(w) == 3) for w in words(3)}
        m = minimum(BITS, samples)
        self.assertEqual((m.slots, len(m.representatives)), (2, 3))

    def test_seven(self):
        with redirect_stdout(StringIO()):
            report = study(LEVELS, 4, READERS)
        self.check_saved(report, "relay_history", "seven")
        self.assertEqual([r["states"] for r in report["results"][-3:]], [11, 10, 6])
        self.assertEqual(report["results"][-3]["previous_misses"], [91, 77])

    def check_saved(self, report, filename, key):
        saved = json.loads((RESULTS / (filename + ".json")).read_text())[key]
        self.assertEqual(saved["tables"], json.loads(json.dumps(report["tables"])))
        for row, expected in zip(report["results"], saved["results"], strict=True):
            for field in ("depth", "reader", "slots", "states", "pairs", "previous_misses"):
                self.assertEqual(row[field], expected[field])

    def test_binary(self):
        for amp, states, slots in [(.3125, 27, 9), (.625, 3, 1)]:
            with redirect_stdout(StringIO()):
                report = study((-amp, amp), 10, {"signed": decide})
            self.check_saved(report, "relay_binary", str(amp))
            row = report["results"][-1]
            self.assertEqual((row["states"], row["slots"]), (states, slots))
            v = load_table(report["tables"]["signed"])
            for word, raw, expected in row["example"]:
                self.assertEqual(v.run(word)[-1], expected)
                self.assertEqual(decide(raw), expected)
            if amp == .3125:
                self.assertEqual([r["states"] for r in report["results"][-3:]], [22, 22, 27])
                self.assertEqual(report["results"][-2]["previous_misses"], [12, 8])


if __name__ == "__main__":
    unittest.main()
