"""Run from the root with python -m unittest volumes.test_ladder."""
import copy
import json
from pathlib import Path
import unittest

from volumes import ladder as L

HERE = Path(__file__).parent/"ladder"


def load(name):
    return json.loads((HERE/name).read_text(encoding="utf-8"))


class LadderTests(unittest.TestCase):
    def setUp(self):
        self.sheet, self.plan = load("twowant.sheet.json"), load("twowant.plan.json")

    def test_fixture_passes_and_is_canonical(self):
        errors, lines = L.check_sheet(self.sheet)
        self.assertEqual(errors, [])
        self.assertEqual(len(lines), 9)
        self.assertEqual((HERE/"twowant.sheet.json").read_text(encoding="utf-8"), L.canon(self.sheet))
        errors, _, score = L.check_plan(self.plan, self.sheet, lines)
        self.assertEqual(errors, [])
        self.assertEqual(score["distinct_checkpoints"], 5)

    def test_refuses_missing_port_facts(self):
        s = copy.deepcopy(self.sheet)
        del s["scope"]["ports"]["s"]["sign"]
        self.assertTrue(any("sign convention" in e for e in L.check_sheet(s)[0]))

    def test_every_line_needs_clash_and_paraphrases(self):
        s = copy.deepcopy(self.sheet)
        line = s["scope"]["scopes"][0]["wants"][0]
        del line["paraphrases"]["change"]
        del line["clash"]
        errors = L.check_sheet(s)[0]
        self.assertTrue(any("near neighbour" in e for e in errors))
        self.assertTrue(any("clash needs" in e for e in errors))

    def test_shared_channel_names_states_to_keep_apart(self):
        s = copy.deepcopy(self.sheet)
        s["scope"]["scopes"][2]["shares"][0]["keep_apart"] = []
        self.assertTrue(any("keep apart" in e for e in L.check_sheet(s)[0]))

    def test_plan_tracks_sheet_version_and_jobs(self):
        s = copy.deepcopy(self.sheet)
        s["sentence"] += " "
        _, lines = L.check_sheet(s)
        self.assertTrue(any("sheet_sha256" in e for e in L.check_plan(self.plan, s, lines)[0]))
        p = copy.deepcopy(self.plan)
        p["lines"][0]["by"][0]["id"] = "steer_s2"      # a steer cell cannot serve "locate"
        _, lines = L.check_sheet(self.sheet)
        self.assertTrue(any("does job 'steer'" in e for e in L.check_plan(p, self.sheet, lines)[0]))

    def test_uncovered_want_is_an_error(self):
        p = copy.deepcopy(self.plan)
        p["lines"].pop()
        _, lines = L.check_sheet(self.sheet)
        self.assertTrue(any("not covered" in e for e in L.check_plan(p, self.sheet, lines)[0]))


class PassTests(unittest.TestCase):
    def test_v2_shares_the_cord_in_a_pass(self):
        sheet, plan = load("twowant2.sheet.json"), load("twowant2.plan.json")
        errors, lines = L.check_sheet(sheet)
        self.assertEqual(errors, [])
        self.assertNotIn("/fish/cord/decode", lines)          # the cord is no longer a want
        errors, _, score = L.check_plan(plan, sheet, lines)
        self.assertEqual(errors, [])
        self.assertEqual(score["passes"], 1)
        bad = copy.deepcopy(plan)
        bad["passes"][0]["serves"] = ["/fish/cord/carry_steer", "/fish/joint/bend"]   # a bend cannot share a relay
        self.assertTrue(any("cannot serve" in e for e in L.check_plan(bad, sheet, lines)[0]))


class RoundTripTests(unittest.TestCase):
    def test_held_fish_board(self):
        sheet, plan = load("twowant.sheet.json"), load("twowant.plan.json")
        _, lines = L.check_sheet(sheet)
        held = HERE.parent/"held"
        board = json.loads((held/"fish_twowant.json").read_text(encoding="utf-8"))
        gaps = json.loads((held/"fish_twowant.gaps.json").read_text(encoding="utf-8"))
        self.assertEqual(L.check_round_trip(board, plan, lines, gaps), [])
        self.assertTrue(L.check_round_trip(board, plan, lines, gaps[:-1]))   # an unlisted, unlowered want


class V2Tests(unittest.TestCase):
    def test_round_trip_through_the_pass(self):
        sheet, plan = load("twowant2.sheet.json"), load("twowant2.plan.json")
        _, lines = L.check_sheet(sheet)
        held = HERE.parent/"held"
        board = json.loads((held/"fish_twowant2.json").read_text(encoding="utf-8"))
        gaps = json.loads((held/"fish_twowant2.gaps.json").read_text(encoding="utf-8"))
        self.assertEqual(L.check_round_trip(board, plan, lines, gaps), [])

    def test_two_cords_plan_fits_the_same_sheet(self):
        sheet = load("twowant2.sheet.json")
        _, lines = L.check_sheet(sheet)
        errors, _, score = L.check_plan(load("twowant2_two_cords.plan.json"), sheet, lines)
        self.assertEqual(errors, [])
        self.assertEqual((score["passes"], score["hand_rules"]), (0, 8))   # 4 head/clock ops + 2 range adapters per cord

    def test_range_adapter_needs_where_and_retire(self):
        sheet = load("twowant2.sheet.json")
        _, lines = L.check_sheet(sheet)
        plan = load("twowant2_two_cords.plan.json")
        row = next(r for r in plan["lines"] if r["want"] == "/fish/cord/carry_vigour")
        del row["by"][0]["where"]
        del row["by"][-1]["retire"]
        errors, _, _ = L.check_plan(plan, sheet, lines)
        self.assertTrue(any("does not serve" in e for e in errors))
        self.assertTrue(any("retires" in e for e in errors))


class GapTests(unittest.TestCase):
    def test_lowering_gaps(self):
        sheet = load("twowant.sheet.json")
        _, lines = L.check_sheet(sheet)
        ok = [dict(want="/fish/head/vigour", missing="op", name="max", why="threshold needs the eye's maximum")]
        errors, orders = L.check_gaps(ok, lines)
        self.assertEqual(errors, [])
        self.assertIn("op 'max'", orders[0])
        self.assertTrue(L.check_gaps([dict(want="/fish/tail", missing="op", name="x", why="y")], lines)[0])


if __name__ == "__main__":
    unittest.main()
