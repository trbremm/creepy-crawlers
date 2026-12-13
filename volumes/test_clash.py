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


def _rows(sheet, rows):
    """the sheet with each named want's clash replaced (rows = {want id: clash}); cord_k declared"""
    sheet = copy.deepcopy(sheet)
    sheet["scope"]["ports"]["cord_k"] = {"code": "ring", "size": 12, "range": [-2, 2], "role": "internal"}
    for scope in sheet["scope"]["scopes"]:
        for w in scope.get("wants", []):
            if w["id"] in rows:
                w["clash"] = rows[w["id"]]
    return sheet


SHARP = {   # the IR thread's sharper rows (PR 294), wave and carry as proposed back to it
    "clock": {"situations": [{"note": "no inputs", "tick": 0}], "expect": [{"case": 0, "flip": [40, 48], "port": "c"}]},
    "wave": {"situations": [{"c": [0.5, 0], "tick": 0}, {"c": [-0.5, 0], "tick": 0}],
             "expect": [{"differ": [0, 1], "min_gap": 0.05, "port": "y", "tick": 16}]},
    "send": {"situations": [{"s": 0.4, "v": 0, "tick": 0}, {"s": 0, "v": 0.4, "tick": 0}],
             "expect": [{"differ": [0, 1], "min_gap": 0.05, "port": "head_sig", "tick": 4}]},
    "carry": {"situations": [{"head_sig": 0.5, "tick": 0}, {"head_sig": -0.5, "tick": 0}],
              "expect": [{"differ": [0, 1], "min_gap": 0.1, "port": "cord_k", "tick": 20}]},
    "bend": {"situations": [{"s_k": 0, "v_k": 1, "y": 0.5, "tick": 0}, {"s_k": 0, "v_k": 0.4, "y": 0.5, "tick": 0},
                            {"s_k": 1, "v_k": 0, "y": 0.5, "tick": 0}],
             "expect": [{"case": 0, "interval": [0.19, 0.21], "port": "bends", "tick": 0},
                        {"case": 1, "interval": [0.07, 0.09], "port": "bends", "tick": 0},
                        {"case": 2, "interval": [-0.13, -0.11], "port": "bends", "tick": 0}]}}


class ClampedClashes(unittest.TestCase):
    """internal ports run by clamping the node that carries them; differ and flip rows"""
    @classmethod
    def setUpClass(cls):
        FishClashes.setUpClass.__func__(cls)
        cls.sharp = _rows(cls.sheet, SHARP)

    def test_sharper_rows_pass_on_the_board(self):
        ran = {r["want"]: r for r in clash.clashes(self.sharp, self.board)}
        for w in ("/fish/body/clock", "/fish/body/wave", "/fish/cord/send", "/fish/cord/carry", "/fish/joint/bend"):
            self.assertEqual(ran[w]["status"], "pass", ran[w])

    def test_a_pulse_on_the_clock_reaches_one_joint_per_tick(self):
        pulse = copy.deepcopy(SHARP["wave"])
        for st in pulse["situations"]:
            st["pulse"] = True
        pulse["expect"][0]["tick"] = 6
        row = next(r for r in clash.clashes(_rows(self.sheet, {"wave": pulse}), self.board) if r["want"] == "/fish/body/wave")
        self.assertEqual(row["status"], "fail")          # joints 5..11 have not heard it yet at tick 6
        self.assertGreater(row["ranges"][0]["gaps"][4], 0.5)

    def test_one_carrier_fails_the_send_differ_row(self):
        sheet = copy.deepcopy(self.sheet)
        for scope in sheet["scope"]["scopes"]:
            for w in scope.get("wants", []):
                if w["id"] == "send":
                    w["params"]["quarter_ticks"] = 0
        board, _ = lower.lower_twowant(sheet, self.plan)
        row = next(r for r in clash.clashes(self.sharp, board) if r["want"] == "/fish/cord/send")
        self.assertEqual(row["status"], "fail", row)


class FishV2Clashes(unittest.TestCase):
    """the v2 sheet (cord as a share_channel pass) on its lowered board, and the one-carrier control"""
    @classmethod
    def setUpClass(cls):
        cls.sheet = json.loads((HERE/"ladder"/"twowant2.sheet.json").read_bytes())
        cls.plan = json.loads((HERE/"ladder"/"twowant2.plan.json").read_bytes())
        cls.board = json.loads((HERE/"held"/"fish_twowant2.json").read_bytes())

    def test_every_runnable_clash_passes(self):
        rows = clash.clashes(self.sheet, self.board)
        ran = {r["want"]: r["status"] for r in rows if r["status"] != "not runnable"}
        self.assertEqual(sorted(ran), ["/fish/body/clock", "/fish/body/wave", "/fish/cord/carry_steer",
                                       "/fish/cord/carry_vigour", "/fish/joint/bend"])
        self.assertTrue(all(s == "pass" for s in ran.values()), rows)

    def test_one_carrier_fails_the_cross_cases(self):
        plan = copy.deepcopy(self.plan)
        plan["passes"][0]["params"]["quarter_ticks"] = 0
        board, _ = lower.lower_twowant(self.sheet, plan)
        rows = {r["want"]: r for r in clash.clashes(self.sheet, board)}
        for w in ("/fish/cord/carry_steer", "/fish/cord/carry_vigour"):
            self.assertEqual(rows[w]["status"], "fail", rows[w])


if __name__ == "__main__":
    unittest.main()
