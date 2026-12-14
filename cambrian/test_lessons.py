"""Regression evidence and a second check against concrete button histories."""
import json
from itertools import product
from pathlib import Path
import unittest

from . import lessons, reset_sets, curriculum, prefix_pairs, inherit
from .discover import learn, tick, LETTERS
from .generation2 import consumer, partitions


class TestLessons(unittest.TestCase):
    def test_records(self):
        for module in (lessons, reset_sets, curriculum, prefix_pairs, inherit):
            with self.subTest(module=module.__name__):
                record = Path(module.__file__).with_suffix(".json")
                self.assertEqual(json.loads(record.read_text(encoding="utf-8-sig")),
                                 json.loads(json.dumps(module.experiment())))

    def test_compiled_transfer(self):
        for code in (*partitions(), "deliveries"):
            for q in (3, 4):
                probe = consumer(code, q)
                memory, _, _ = learn(probe, lessons=("ABC", "CDA"))
                board = memory.compile()
                for word in product(LETTERS, repeat=4):
                    board.reset()
                    for i, button in enumerate(word, start=1):
                        self.assertEqual(tick(board, button)["answer"], probe(word[:i]))

    def test_wrong_join(self):
        probe = consumer("ABCD", 4)
        bad, _, _ = learn(probe, lessons=("ABCD", "ACDB"))
        self.assertTrue(probe("ABDC"))
        self.assertFalse(bad("ABDC"))
        with self.assertRaises(ValueError):
            learn(probe, lessons=("ABE",))
