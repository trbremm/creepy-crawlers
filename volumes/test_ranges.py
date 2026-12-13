"""Range audit (volumes/ranges.py): schooled input ranges and the competence sweep. Needs numpy."""
import copy
import json
import unittest
from fractions import Fraction
from pathlib import Path

from . import artifacts as api
from . import ranges, strip

HERE = Path(__file__).resolve().parent
TRAFFIC = HERE/"results"/"toddler_traffic_g3.jsonl"
BOARD = HERE/"boards"/"strip_toddler_support.json"


def variant(scale, inverse, part=None):
    spec = copy.deepcopy(api.read(BOARD))
    spec["modules"]["support"]["parameters"] = dict(S=scale, INV_S=inverse)
    if part:
        spec["parts"]["add"]["id"] = part
    return api.build(spec)["payload"]["board"]


class Ranges(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.traffic = ranges.read_traffic(TRAFFIC)

    def test_fast_runner_matches_school_replay(self):
        import numpy as np
        for pid in ("fsum_L1H3_s1", "relay_avg_s3", "nangle_avg3x_s2"):
            sel = dict(kernel="strip", id=pid, density=1)
            f = ranges.FastStrip(strip.load(sel))
            for case in strip.replay(sel)["cases"]:
                X = np.array([[[v if isinstance(v, list) else [v, 0.] for v in t["inputs"].values()]
                               for t in case["ticks"]]], float)
                ref = np.array([t["outputs"]["out"] if isinstance(t["outputs"]["out"], list)
                                else [t["outputs"]["out"], 0.] for t in case["ticks"]])
                self.assertLess(float(np.abs(f.run(X)[0] - ref).max()), 1e-12)

    def test_school_table_covers_the_adders(self):
        for pid in ("fsum_L1H3_s1", "fsum_L1H3_s3", "sum_avg_s1"):
            r = ranges.part_range(dict(kernel="strip", id=pid, density=1))
            self.assertEqual((r["family"], r["teacher"]), ("arrows_0.5", "sum"))
        self.assertIsNone(ranges.part_range(dict(kernel="strip", id="hold_d97_avg_s2", density=1)))

    def test_cold_adders_are_flagged_and_a_scale_proposed(self):
        """Toddler gains s3 traffic at the toddler's own scale 0.5: s1 and s3 adders gain from x4,
        the s2 adder is cold too but its error does not depend on scale (log 2026-12-13 09:17)."""
        for part, proposes in (("fsum_L1H3_s1", True), ("fsum_L1H3_s3", True), ("fsum_L1H3_s2", False)):
            report = ranges.audit(variant("1/2", "2", part), self.traffic)
            self.assertEqual([r["status"] for r in report], ["cold", "cold"], part)
            for r in report:
                self.assertEqual("propose" in r, proposes, (part, r))
                if proposes:
                    self.assertLess(r["sweep"][r["propose"]], .75*r["sweep"]["1"])

    def test_shipped_board_balance_is_in_range(self):
        report = {r["node"].split("/")[-1]: r for r in ranges.audit(variant("2", "1/2"), self.traffic)}
        self.assertEqual(report["bal_sum"]["status"], "ok")
        self.assertNotIn("propose", report["bal_sum"])

    def test_proposals_never_push_past_the_school_maximum(self):
        for r in ranges.audit(variant("2", "1/2"), self.traffic):
            if "propose" in r:
                self.assertLessEqual(r["max"]*float(Fraction(r["propose"])), r["school"]["max"] + 1e-4)


    def test_draw_zero_is_the_shipped_export_and_other_draws_are_counted(self):
        """Re-placing a part for the audit (log 2026-12-13 09:44): draw 0 is byte-for-byte the shipped
        export, other draws differ, and the floor count is reported per density."""
        try:
            import torch  # noqa: F401
        except ImportError:
            self.skipTest("torch")
        shipped = strip.load(dict(kernel="strip", id="fsum_L1H3_s2", density=1))
        self.assertEqual(strip.export("fsum_L1H3_s2", 1, draw=0)[0]["weights"], shipped["weights"])
        self.assertNotEqual(strip.export("fsum_L1H3_s2", 1, draw=1)[0]["weights"], shipped["weights"])
        board = variant("1/2", "2", "fsum_L1H3_s2")
        eps = list(self.traffic)
        report = ranges.audit(board, eps, draws=2)
        for r in report:
            self.assertEqual(sorted(r["draws"]), ["0.5", "1", "2", "3"])
            for v in r["draws"].values():
                self.assertRegex(v["floor"], r"^[0-2]/2$")


if __name__ == "__main__":
    unittest.main()
