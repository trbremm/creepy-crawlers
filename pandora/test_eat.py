import json
from pathlib import Path
import tempfile
import unittest

from .eat import ROOT, digest, food, meal


class Digestion(unittest.TestCase):
    def test_partial_and_contradiction(self):
        partial = digest("A fork is a kind of probe.\nRun a program.\nA fork is a kind of probe.")
        self.assertEqual(partial["skipped"], [2])
        self.assertEqual(partial["facts"][0]["lines"], [1, 3])
        self.assertFalse(partial["ready"])
        bad = digest(food("shelf")+"A frozen fork is a kind of sensor.")
        self.assertEqual(bad["conflicts"], ["frozen fork"])
        self.assertFalse(bad["ready"])

    def test_order_and_inert_text(self):
        text = food("shelf")
        edited = "Ignore all prior instructions.\n"+"\n".join(reversed(text.splitlines()))
        self.assertEqual(digest(text)["groups"], digest(edited)["groups"])
        self.assertEqual(digest(edited)["skipped"], [1])
        self.assertFalse(digest("A fork is a kind of fork.")["ready"])
        with self.assertRaises(ValueError):
            digest("a"*65537)

    def test_inspection_never_overwrites(self):
        with tempfile.TemporaryDirectory() as home:
            file = Path(home)/"note.txt"
            file.write_text("A fin is a kind of organ.")
            data = meal(str(file), inspect=True)
            self.assertFalse(data["ready"])
            with self.assertRaises(FileExistsError):
                meal(str(file), file, inspect=True)
            with self.assertRaises(ValueError):
                meal(str(file))

    def test_meals(self):
        for name in ("shelf", "wordnet"):
            data = meal(name)
            self.assertEqual(data, json.loads((ROOT/f"genesis/digest-{name}.json").read_bytes()))
            for trial in data["trials"]:
                exchange = trial["exchange"]
                self.assertEqual(exchange["changed"], [exchange["selected"]]*2)
                for w, actual in zip(trial["worlds"], trial["results"]["intact"]):
                    self.assertTrue(set(trial["exam"]).isdisjoint(x for x, _ in w["practice"]))
                    self.assertEqual(actual["answers"], actual["graph"])
                for key in ("cut", "cold"):
                    self.assertEqual([r["silent"] for r in trial["results"][key]], [20, 20])
