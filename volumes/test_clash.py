"""The sheet's clashes run on the lowered fish (volumes/clash.py), and a control that merges the two
wants (both on one carrier, water/twowant.py arm shared_same) fails them."""
import copy
import json
import unittest
from pathlib import Path

from . import clash, lower

HERE = Path(__file__).resolve().parent


class FishClashes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sheet = json.loads((HERE/"ladder"/"twowant.sheet.json").read_bytes())
        cls.plan = json.loads((HERE/"ladder"/"twowant.plan.json").read_bytes())
        cls.board = json.loads((HERE/"held"/"fish_twowant.json").read_bytes())

    def test_runnable_clashes_pass_on_the_board(self):
        rows = clash.clashes(self.sheet, self.board)
        ran = {r["want"]: r["status"] for r in rows if r["status"] != "not runnable"}
        self.assertIn("/fish/cord/decode", ran)
        self.assertEqual(sum(1 for w in ran if w.startswith("share")), 2)
        self.assertTrue(all(s == "pass" for s in ran.values()), rows)

    def test_one_carrier_for_both_wants_fails_keep_apart(self):
        sheet = copy.deepcopy(self.sheet)
        for scope in sheet["scope"]["scopes"]:
            for w in scope.get("wants", []):
                if w["id"] == "send":
                    w["params"]["quarter_ticks"] = 0
        board, _ = lower.lower_twowant(sheet, self.plan)
        rows = clash.clashes(self.sheet, board)
        merged = [r for r in rows if r["want"].startswith("share") and "v = +0.4" in r["want"]]
        self.assertEqual([r["status"] for r in merged], ["fail"])


if __name__ == "__main__":
    unittest.main()
