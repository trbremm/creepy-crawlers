"""Independent geometry and negative controls for the Mendel snapshot."""
import json
import runpy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from mendel import bank


class BankTests(unittest.TestCase):
    def test_interaction(self):
        read = runpy.run_path(str(bank.ROOT / "volumes/check_moire_genome.py"))["read"]
        data = bank.artifacts.read(bank.BANK)
        pair, = [p for p in data["pairs"] if p.get("disagree") == 0]
        self.assertEqual(pair["different"], ["width"])
        self.assertEqual(sum(map(len, pair["shared_edits"].values())), 13)
        self.assertEqual(len(pair["joint"]), 90)
        self.assertEqual(sum(r["disagree"] > 0 for r in pair["joint"]), 14)
        edits = [({}, 0)]
        for field, values in pair["shared_edits"].items():
            edits.extend(({field: int(v)}, n) for v, n in values.items())
        edits.extend((r["edit"], r["disagree"]) for r in pair["joint"])
        for edit, expected in edits:
            outputs = []
            for key in ("a", "b"):
                letters = data["recipes"][pair[key]]["letters"] | edit
                g = tuple(letters[k] for k in bank.FIELDS)
                outputs.append(read(g) > 0)
                np.testing.assert_array_equal(outputs[-1], bank.decisions(g))
            self.assertEqual(np.count_nonzero(outputs[0] != outputs[1]), expected)

    def test_damaged_records(self):
        rows = bank.artifacts.read(bank.DATA / "moire_genome.json")
        with tempfile.TemporaryDirectory() as folder, patch.object(bank, "DATA", Path(folder)),                 patch.object(bank, "ROOT", Path(folder)):
            path = Path(folder) / "moire_genome.json"
            for bad in [rows[:-1], [rows[0], *rows], [dict(rows[0], mask="0")],
                        [dict(rows[0], gene=[8, 4, 4, 0])], [dict(rows[0], held={})]]:
                path.write_text(json.dumps(bad))
                with self.assertRaises(ValueError):
                    bank.collect_gratings({})


if __name__ == "__main__":
    unittest.main()
