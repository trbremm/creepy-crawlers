import json
from pathlib import Path
import tempfile
import unittest

from .descriptions import Reader, load, digest, HOME
from .description_search import Search
from .description_study import study


class Descriptions(unittest.TestCase):
    def test_digest(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"wrong.zip"
            path.write_bytes(b"not the lexicon")
            with self.assertRaises(ValueError):
                digest(path)

    def test_ambiguity(self):
        reader = Reader([("1", ["x"], "young dog"), ("2", ["x"], "young cat"),
                         ("3", ["dog"], "animal"), ("4", ["cat"], "animal")])
        self.assertEqual(reader.read("draw an x")["choice"], "NONE")

    def test_modifier_addresses(self):
        a,b = "circular eyes and sparkling wings", "sparkling eyes and circular wings"
        search = Search(Reader([("1", ["first"], a), ("2", ["second"], b)]))
        self.assertEqual(search.rank(a, "rare"), search.rank(b, "rare"))
        self.assertEqual(search.rank(a)[0], "1")
        self.assertEqual(search.rank(b)[0], "2")
        top = search.explain(b)["candidates"][0]
        self.assertEqual(top["sense"], "2")
        for hit in top["matched"]:
            self.assertEqual(b[slice(*hit["query"])], top["description"][slice(*hit["source"])])

    def test_no_action_from_search(self):
        r = Reader([("1", ["dog"], "bright brown fur")])
        self.assertEqual(r.read("bright brown")["reference"], "DOG")
        self.assertEqual(r.read("bright brown")["choice"], "NONE")

    def test_study_and_receipt(self):
        self.assertEqual(study(), json.loads((HOME/"study.json").read_bytes()))
        self.assertEqual(load().read("Draw a puppy."),
                         json.loads((HOME/"puppy.json").read_bytes())["selections"][0])
