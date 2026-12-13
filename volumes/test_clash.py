"""The sheet's clashes run on the lowered fish (volumes/clash.py): every runnable row passes on the
v2 board, and controls that should fail them do (both wants on one carrier; a one-tick pulse read at
a single tick; a keep_apart pair on the merged carrier)."""
import copy
import json
import unittest
from pathlib import Path

from . import clash, lower

HERE = Path(__file__).resolve().parent


def _one_carrier(plan):
    plan = copy.deepcopy(plan)
    plan["passes"][0]["params"]["quarter_ticks"] = 0
    return plan


class FishV2Clashes(unittest.TestCase):
    """the v2 sheet (cord as a share_channel pass) on its lowered board"""
    @classmethod
    def setUpClass(cls):
        cls.sheet = json.loads((HERE/"ladder"/"twowant2.sheet.json").read_bytes())
        cls.plan = json.loads((HERE/"ladder"/"twowant2.plan.json").read_bytes())
        cls.board = json.loads((HERE/"held"/"fish_twowant2.json").read_bytes())

    def test_every_runnable_clash_passes(self):
        rows = clash.clashes(self.sheet, self.board)
        ran = {r["want"]: r["status"] for r in rows if r["status"] != "not runnable"}
        self.assertEqual(sorted(ran), ["/fish/body/clock", "/fish/body/wave", "/fish/cord/carry_steer",
                                       "/fish/cord/carry_vigour", "/fish/head/locate", "/fish/head/turn",
                                       "/fish/head/vigour", "/fish/joint/bend"])   # the head runs since sheet 49d0028097d4
        self.assertTrue(all(s == "pass" for s in ran.values()), rows)

    def test_one_carrier_fails_the_cross_cases(self):
        board, _ = lower.lower_twowant(self.sheet, _one_carrier(self.plan))
        rows = {r["want"]: r for r in clash.clashes(self.sheet, board)}
        for w in ("/fish/cord/carry_steer", "/fish/cord/carry_vigour"):
            self.assertEqual(rows[w]["status"], "fail", rows[w])

    def test_a_pulse_on_the_clock_reaches_one_joint_per_tick(self):
        sheet = copy.deepcopy(self.sheet)
        wave = next(w for s in sheet["scope"]["scopes"] for w in s.get("wants", []) if w["id"] == "wave")
        for st in wave["clash"]["situations"]:
            st["pulse"] = True
        wave["clash"]["expect"][0]["tick"] = 6
        row = next(r for r in clash.clashes(sheet, self.board) if r["want"] == "/fish/body/wave")
        self.assertEqual(row["status"], "fail")          # joints 5..11 have not heard it yet at tick 6
        self.assertGreater(row["ranges"][0]["gaps"][4], 0.5)

    def test_keep_apart_separates_the_wants_and_the_merged_carrier_does_not(self):
        sheet = copy.deepcopy(self.sheet)
        cord = next(s for s in sheet["scope"]["scopes"] if s["id"] == "cord")
        cord["shares"] = [{"carries": ["s", "v"], "channel": "cord",
                           "keep_apart": [["s = +0.4, v = 0", "s = 0, v = +0.4"]]}]
        good = [r for r in clash.clashes(sheet, self.board) if r["want"].startswith("share")]
        merged, _ = lower.lower_twowant(self.sheet, _one_carrier(self.plan))
        bad = [r for r in clash.clashes(sheet, merged) if r["want"].startswith("share")]
        self.assertEqual([r["status"] for r in good], ["pass"])
        self.assertEqual([r["status"] for r in bad], ["fail"])


class RingElements(unittest.TestCase):
    """one value per ring element: a joint wired to the wrong clock copy passes a clash that clamps every
    joint to the same y, and fails one that gives each joint its own (the hive thread's mutant, L56)"""
    @classmethod
    def setUpClass(cls):
        FishV2Clashes.setUpClass.__func__(cls)
        cls.miswired = copy.deepcopy(cls.board)
        cls.miswired["modules"]["fish"]["nodes"]["joint5"]["inputs"]["y"] = "body.y6"

    def _bend(self, y, interval):
        sheet = copy.deepcopy(self.sheet)
        bend = next(w for s in sheet["scope"]["scopes"] for w in s.get("wants", []) if w["id"] == "bend")
        bend["clash"] = {"situations": [{"s_k": 0, "v_k": 1, "y": y, "tick": 0}],
                         "expect": [{"case": 0, "port": "bends", "tick": 0, "interval": interval}]}
        return sheet

    def test_shared_value_cannot_see_the_miswired_joint(self):
        sheet = self._bend(0.5, [0.19, 0.21])
        for board in (self.board, self.miswired):
            row = next(r for r in clash.clashes(sheet, board) if r["want"] == "/fish/joint/bend")
            self.assertEqual(row["status"], "pass")

    def test_a_ramp_finds_it(self):
        ramp = [0.05*(k + 1) for k in range(12)]
        sheet = self._bend(ramp, [[0.4*y - 0.005, 0.4*y + 0.005] for y in ramp])
        rows = {id(b): next(r for r in clash.clashes(sheet, b) if r["want"] == "/fish/joint/bend")
                for b in (self.board, self.miswired)}
        self.assertEqual(rows[id(self.board)]["status"], "pass")
        self.assertEqual(rows[id(self.miswired)]["status"], "fail")

    def test_wrong_length_is_refused(self):
        with self.assertRaises(ValueError):
            clash.clashes(self._bend([0.1, 0.2], [0.0, 1.0]), self.board)


class ElementAndArrive(unittest.TestCase):
    """rows that name one ring element, and arrive rows (when a chain's signal reaches a joint)"""
    @classmethod
    def setUpClass(cls):
        FishV2Clashes.setUpClass.__func__(cls)
        cls.late = copy.deepcopy(cls.board)   # a lowering that adds two ticks of lag before the wave
        cls.late["modules"]["fish/body"]["nodes"]["wave__wire__in"]["inputs"][0]["delay"] += 2

    def _wave(self, expect):
        sheet = copy.deepcopy(self.sheet)
        wave = next(w for s in sheet["scope"]["scopes"] for w in s.get("wants", []) if w["id"] == "wave")
        wave["clash"]["expect"] = expect
        return sheet

    def _row(self, sheet, board):
        return next(r for r in clash.clashes(sheet, board) if r["want"] == "/fish/body/wave")

    def test_arrive_catches_added_lag(self):
        sheet = self._wave([{"case": 0, "port": "y", "element": 6, "arrive": [7, 9], "level": 0.3}])
        good, late = self._row(sheet, self.board), self._row(sheet, self.late)
        self.assertEqual((good["status"], good["ranges"][0]["first"]), ("pass", 8))
        self.assertEqual((late["status"], late["ranges"][0]["first"]), ("fail", 10))

    def test_element_rows_read_one_joint(self):
        # at tick 6 only joints 0..4 have heard the held clock: element 4 differs, element 8 does not yet
        heard = self._wave([{"differ": [0, 1], "min_gap": 0.05, "port": "y", "tick": 6, "element": 4}])
        silent = self._wave([{"differ": [0, 1], "min_gap": 0.05, "port": "y", "tick": 6, "element": 8}])
        self.assertEqual(self._row(heard, self.board)["status"], "pass")
        self.assertEqual(self._row(silent, self.board)["status"], "fail")


class Mutants(unittest.TestCase):
    """standard wrong builds from the board's structure (python -m volumes.clash --mutants)"""
    @classmethod
    def setUpClass(cls):
        FishV2Clashes.setUpClass.__func__(cls)
        cls.ms = {m[0]: m for m in clash.mutants(cls.board)}

    def test_generated_from_structure(self):
        self.assertEqual(len(self.ms), 71)   # 67 + the head: steer delay 1 -> 0, 2; threshold literal negated, doubled
        self.assertIn("fish:joint6.y reads body.y7 instead of body.y6", self.ms)
        self.assertIn("fish/cord/demodulate:pass_cord_demodulate__divide__sg literal 2 doubled", self.ms)

    def test_a_doubled_steer_gain_is_killed_and_an_equivalent_swap_survives(self):
        """v and y feed a product, so swapping them is the same build: a survivor is a question, not a fault"""
        rep = {
            k: [r["want"] for r in clash.clashes(self.sheet, clash._apply(self.board, self.ms[k])) if r["status"] == "fail"]
            for k in ("fish/cord/demodulate:pass_cord_demodulate__divide__sg literal 2 doubled",
                      "fish:joint6 inputs v and y swapped")}
        self.assertIn("/fish/cord/carry_steer", rep["fish/cord/demodulate:pass_cord_demodulate__divide__sg literal 2 doubled"])
        self.assertEqual(rep["fish:joint6 inputs v and y swapped"], [])


if __name__ == "__main__":
    unittest.main()


class HeadClashes(unittest.TestCase):
    """numeric head clashes on the whole fish: eye rings map onto board inputs eye0..eye11, the bearing
    arrow is read per component ("component": "x" | "y") and clamped as [x, y] inside the head"""
    @classmethod
    def setUpClass(cls):
        FishV2Clashes.setUpClass.__func__(cls)
        sheet = copy.deepcopy(cls.sheet)
        head = next(s for s in sheet["scope"]["scopes"] if s["id"] == "head")
        head["ports"]["bearing"]["code"] = "arrow"
        w = {x["id"]: x for x in head["wants"]}

        def one(i):
            return [.3 if k == i else 0. for k in range(12)]
        w["locate"]["clash"] = {"situations": [{"eye": one(3)}, {"eye": one(9)}, {"eye": one(0)}], "expect": [
            {"case": 0, "port": "bearing", "component": "y", "interval": [.05, 1], "tick": 3},
            {"case": 1, "port": "bearing", "component": "y", "interval": [-1, -.05], "tick": 3},
            {"case": 2, "port": "bearing", "component": "x", "interval": [.05, 1], "tick": 3},
            {"case": 2, "port": "bearing", "component": "y", "interval": [-.05, .05], "tick": 3}]}
        w["turn"]["clash"] = {"situations": [{"bearing": [0, .5]}, {"bearing": [0, -.5]}], "expect": [
            {"case": 0, "port": "s", "interval": [.05, 1.5], "tick": 3},
            {"case": 1, "port": "s", "interval": [-1.5, -.05], "tick": 3}]}
        w["vigour"]["clash"] = {"situations": [{"eye": [.3]*12}, {"eye": [0.]*12}, {"eye": one(3)}], "expect": [
            {"case": 0, "port": "v", "interval": [.9, 1.1], "tick": 0},
            {"case": 1, "port": "v", "interval": [.3, .5], "tick": 0},
            {"case": 2, "port": "v", "interval": [.9, 1.1], "tick": 0}]}
        cls.head_sheet = sheet

    def test_head_clashes_run_and_pass(self):
        rows = {r["want"]: r["status"] for r in clash.clashes(self.head_sheet, self.board)}
        for want in ("/fish/head/locate", "/fish/head/turn", "/fish/head/vigour"):
            self.assertEqual(rows[want], "pass", want)

    def test_a_negated_threshold_is_killed(self):
        m = next(m for m in clash.mutants(self.board) if m[0] == "fish/head:vigour__threshold literal 1/20 negated")
        rows = {r["want"]: r["status"] for r in clash.clashes(self.head_sheet, clash._apply(self.board, m))}
        self.assertEqual(rows["/fish/head/vigour"], "fail")
