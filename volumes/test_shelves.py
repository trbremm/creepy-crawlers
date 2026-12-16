"""Run from the root with python -m unittest volumes.test_shelves."""
import json
from pathlib import Path
import tempfile
import unittest
from volumes import shelves as S


class ShelfTests(unittest.TestCase):
    def test_inventory_and_snapshot(self):
        data = S.inventory()
        ids = [r["id"] for r in data["parts"]]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual(set(ids),{p.stem for p in S.PARTS.glob("*.pt")})
        self.assertEqual(S.PAGE.read_text(encoding="utf-8"),S.javascript(data),
                         "Refresh with python -m volumes.shelves --build")

    def test_exclusions(self):
        self.assertEqual(S.classify({"ready":True,"held":"regression"},True),"held")
        self.assertEqual(S.classify({"ready":True},False),"missing")
        self.assertEqual(S.classify({"ready":"false"},True),"experimental")
        self.assertEqual(S.classify({"ready":True},True),"ready")

    def test_future_part(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"new.json"
            path.write_text(json.dumps(dict(name="old",job="fly backwards",ready=True)))
            row, = S.inventory(path.parent)["parts"]
            self.assertEqual((row["id"],row["declared"],row["shelf"],row["status"]),
                             ("new","old","unassigned","missing"))
            self.assertIsNone(row["weights"])

    def test_selector(self):
        data = S.inventory()
        ready = list(S.select(data,status="ready",require_port=True))
        self.assertTrue(ready)
        self.assertTrue(all(r["port"] and r["weights"] and not r["held"] for r in ready))
        self.assertEqual(list(S.select(data,shelf="decisions",query="GATE_REST",status="ready",require_port=True)),
                         [r for r in ready if r["job"]=="gate_rest"])

    def test_made_of(self):
        self.assertEqual(S.made_of({"kind":"cell"}),"volume")
        self.assertEqual(S.made_of({"kind":"mlp"}),"undeclared")
        self.assertEqual(S.made_of({"kind":"mlp","made_of":"tensor"}),"tensor")
        with self.assertRaises(ValueError):
            S.made_of({"made_of":"magic"})
        self.assertEqual(S.links({"rule":"averaged links (divided by density)"}),"averaged")
        self.assertEqual(S.links({"runtime":"library/density.py DenseStrip (norm=False)"}),"summed")
        self.assertEqual(S.links({}),"not recorded")
        data = S.inventory()
        self.assertFalse([r["id"] for r in data["parts"] if r["made_of"]=="undeclared"],
                         "Declare made_of in these parts' metadata")
        self.assertTrue(all(o["made_of"] in S.MADE_OF for o in data["outside"]))
        mixed, = [b for b in data["boards"] if b["id"]=="mixed"]
        self.assertEqual(mixed["nodes"],{"compiled":6,"geometry":1})

    def test_density(self):
        data = S.inventory()
        ready = [r for r in data["parts"] if r["status"]=="ready"]
        self.assertFalse([r["id"] for r in ready if not r["density"]],
                         "Give these ready parts a density line (library/density_status.py)")
        relay, = [r for r in data["parts"] if r["id"]=="relay_avg_s3"]
        self.assertEqual(relay["density"]["verdict"],"holds-1x-3x")

