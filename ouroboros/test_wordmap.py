import csv
import unittest

from mendel import ouro_reflex
from . import wordmap as atlas


class WordMap(unittest.TestCase):
    def test_inventory(self):
        index = atlas.load()
        with atlas.DATA.with_name("word_map.csv").open(encoding="utf8") as file:
            rows = list(csv.DictReader(file))
        self.assertEqual(len(rows), 13464)
        self.assertEqual([r["word"] for r in rows], sorted(index))
        for row in rows:
            expected = atlas.describe(index, row["word"])
            expected["candidates"] = " ".join(expected["candidates"])
            self.assertEqual(row, {k: str(v) for k,v in expected.items()})

    def test_direction(self):
        index = atlas.load()
        never = atlas.describe(index, "never")
        self.assertEqual((never["modifier_previous"],never["modifier_following"]), (0,175))
        self.assertEqual(atlas.describe(index, "or")["bridges"],808)
        self.assertEqual(atlas.describe(index, "zzzzzzunknown")["candidates"], ["unresolved"])

    def test_pairs(self):
        self.assertIn(("paired","either ... or",(0,1),(2,3)),
                      list(atlas.spans("Either red or blue")))
        self.assertFalse(list(atlas.spans("Either red. Or blue")))
        self.assertIn(("time","no longer",(0,2)), list(atlas.spans("No longer open")))

    def test_no_privileged_word(self):
        with self.assertRaises(ValueError):
            ouro_reflex.grow(dict(ouro_reflex.write(), never=2))
