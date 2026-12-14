"""Cross-check each apparent identification against the complete transcript."""
from pathlib import Path
import json
import unittest

from .adapt import read
from .outside import experiment


class TestOutside(unittest.TestCase):
    def test_replay(self):
        record = json.loads(Path(__file__).with_name("outside.json").read_text())
        self.assertEqual(json.loads(json.dumps(experiment())), record)
        tables = {}
        for world in ("smol", "qwen"):
            for phase in ("test", "frozen"):
                for r in read(phase, world):
                    if len(r["case"]) == 4:
                        tables.setdefault(world + "/" + r["name"], {})[tuple(r["case"])] = r["action"]
        for key, result in record.items():
            if key == "triggers":
                continue
            candidates = {name for name, table in tables.items() if next(iter(table))[0] == key[:2]}
            self.assertEqual(candidates, {name for r in result["records"] for name in r["omitted"]})
            for row in result["records"]:
                actual = tables[row["omitted"][0]]
                for alias in row["omitted"]:
                    self.assertEqual(actual, tables[alias])
                survivors = {name for name in candidates if tables[name] != actual and
                             all(tables[name][tuple(x)] == actual[tuple(x)] for x in row["asked"])}
                if row["chosen"]:
                    self.assertIn(row["chosen"], survivors)
                    self.assertTrue(all(tables[name] == tables[row["chosen"]] for name in survivors))
                else:
                    self.assertFalse(survivors)
