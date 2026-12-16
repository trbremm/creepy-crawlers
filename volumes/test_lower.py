"""Lowering helpers (volumes/lower.py): the fish's hand demodulator as declared board nodes, against
water/twowant.py's own Delay and Mean classes (needs torch, which twowant imports)."""
import math
import unittest

from . import artifacts as api
from . import lower
from .mixed_board import MixedRunner


def demod_board():
    nodes = {}
    s = lower.demodulator(nodes, "@cord", "@y", 16, 0, "1/2", "steer")
    v = lower.demodulator(nodes, "@cord", "@y", 16, 4, "1/2", "vigour", lo=0, hi="3/2")
    return {"version": 1, "description": "test: the two-want fish's demodulator for one joint",
            "parts": {"cord": {"kernel": "strip", "id": "relay_avg_s3", "density": 1}},
            "entry": "joint",
            "modules": {"joint": {"inputs": {"cord": "dip64", "y": "dip64", "head": "dip64"},
                                  "nodes": {**nodes,
                                            "relay": {"op": "cord", "inputs": ["@head"]}},
                                  "outputs": {"steer": {"type": "dip64", "source": s},
                                              "vigour": {"type": "dip64", "source": v},
                                              "relay": {"type": "dip64", "source": "relay.out"}}}}}


class Demodulator(unittest.TestCase):
    @unittest.skipUnless(__import__("importlib").util.find_spec("torch"), "no torch")
    def test_matches_the_fishs_hand_demodulator(self):
        import sys
        import numpy as np
        from .strip import ROOT
        sys.path.insert(0, str(ROOT/"water"))
        import twowant as TW
        runner = MixedRunner(api.build(demod_board())["payload"]["board"])
        yq, mI, mQ, mYI, mYQ = TW.Delay(1, 4), TW.Mean(1), TW.Mean(1), TW.Mean(1), TW.Mean(1)
        worst = 0.
        for t in range(200):
            y = math.cos(2*math.pi*t/16 + .3)
            sw, vw = (.7 if t < 90 else -.4), (.3 if t < 50 else 1.1)
            cord = .5*(sw*y + vw*math.cos(2*math.pi*(t-4)/16 + .3))   # both wants on the joint's own carrier copy
            refQ = yq.step(np.array([y]))
            s = mI.step(np.array([cord*y]))/(TW.G*np.maximum(mYI.step(np.array([y*y])), 1e-3))
            v = mQ.step(cord*refQ)/(TW.G*np.maximum(mYQ.step(refQ*refQ), 1e-3))
            s, v = float(np.clip(s, -1.5, 1.5)[0]), float(np.clip(v, 0, 1.5)[0])
            got = runner.step(dict(cord=cord, y=y, head=0.))
            worst = max(worst, abs(got["steer"] - s), abs(got["vigour"] - v))
        self.assertLess(worst, 1e-12)
        self.assertAlmostEqual(got["steer"], -.4, delta=.1)    # it decodes the wants, not just copies the math
        self.assertAlmostEqual(got["vigour"], 1.1, delta=.1)

    @unittest.skipUnless(__import__("shutil").which(__import__("os").environ.get("CXX", "c++")), "no C++ compiler")
    def test_native_matches(self):
        import tempfile
        from pathlib import Path
        from .native_board import NativeHandle, build
        payload = api.build(demod_board())["payload"]
        with tempfile.TemporaryDirectory() as temp:
            path = build(payload["board"], Path(temp)/"brain.so")
            self.assertLess(api.field_replay(payload, NativeHandle(payload["board"], 1, path=path)), 1e-10)


class FishV2FromPlan(unittest.TestCase):
    """volumes/ladder/twowant2.{sheet,plan}.json: the cord is one share_channel pass serving
    carry_steer and carry_vigour -> volumes/held/fish_twowant2.json (v1, the cord as want lines, retired 12-13)."""

    @classmethod
    def setUpClass(cls):
        import json
        from .strip import ROOT
        L, H = ROOT/"volumes"/"ladder", ROOT/"volumes"/"held"
        cls.sheet = json.loads((L/"twowant2.sheet.json").read_bytes())
        cls.plan = json.loads((L/"twowant2.plan.json").read_bytes())
        cls.board, cls.gaps = lower.lower_twowant(cls.sheet, cls.plan)
        cls.held = json.loads((H/"fish_twowant2.json").read_bytes())
        cls.held_gaps = json.loads((H/"fish_twowant2.gaps.json").read_bytes())

    def test_lowering_reproduces_the_held_board_and_gaps(self):
        self.assertEqual(self.board, self.held)
        self.assertEqual(self.gaps, self.held_gaps)

    def test_round_trip_reads_the_pass_back_as_one_unit(self):
        skip = {g["want"] for g in self.gaps}
        back = lower.rederive(self.held)
        self.assertEqual(back, lower.plan_view(self.plan, skip))
        self.assertIn("pass:cord", back)
        self.assertIn("modulate:delay", back["pass:cord"]["ops"])
        self.assertIn("demodulate:mean", back["pass:cord"]["ops"])

    def test_missing_pass_parameter_is_refused(self):
        import copy
        plan = copy.deepcopy(self.plan)
        plan["passes"][0]["params"].pop("quarter_ticks")
        with self.assertRaises(lower.Gap):
            lower.lower_twowant(self.sheet, plan)

    def test_pass_stage_without_its_ops_is_refused(self):
        import copy
        plan = copy.deepcopy(self.plan)
        p = plan["passes"][0]
        p["by"] = [b for b in p["by"] if not (b.get("stage") == "demodulate" and b.get("op") == "mean")]
        with self.assertRaises(lower.Gap):
            lower.lower_twowant(self.sheet, plan)


class FishTwoCords(unittest.TestCase):
    """the owner's experimental condition, other arm: volumes/ladder/twowant2_two_cords.plan.json, one
    relay cord (12 x relay_avg_s2) per want, no shared channel"""

    @classmethod
    def setUpClass(cls):
        import copy
        import json
        from .strip import ROOT
        L = ROOT/"volumes"/"ladder"
        cls.sheet = json.loads((L/"twowant2.sheet.json").read_bytes())
        plan = json.loads((L/"twowant2_two_cords.plan.json").read_bytes())
        cls.bare, cls.adapted = copy.deepcopy(plan), copy.deepcopy(plan)
        for p, gains in ((cls.bare, False), (cls.adapted, True)):
            for ln in p["lines"]:
                if ln["want"].startswith("/fish/cord/"):
                    ln["by"] = [b for b in ln["by"] if not (b["kind"] == "op" and b["op"] == "gain")]
                    if gains:
                        ln["by"] += [{"kind": "op", "op": "gain", "made_of": "hand rule", "params": {"k": "1/2"}, "where": "in"},
                                     {"kind": "op", "op": "gain", "made_of": "hand rule", "params": {"k": "2"}, "where": "out"}]

    def test_round_trip(self):
        for plan in (self.bare, self.adapted):
            board, gaps = lower.lower_twowant(self.sheet, plan)
            self.assertEqual(lower.rederive(board), lower.plan_view(plan, {g["want"] for g in gaps}))
            self.assertEqual(gaps, [])

    def test_a_relay_cord_squashes_full_vigour_without_a_range_adapter(self):
        """relay_avg_s2 was schooled on |x| up to ~.48: v = 1.0 arrives as ~.7 at the tail; halving in and
        doubling out (what the shared cord's G = 1/2 does implicitly) passes every carry row"""
        from . import clash
        for plan, want in ((self.bare, "fail"), (self.adapted, "pass")):
            board, _ = lower.lower_twowant(self.sheet, plan)
            rows = {r["want"]: r for r in clash.clashes(self.sheet, board)}
            self.assertEqual(rows["/fish/cord/carry_vigour"]["status"], want, rows["/fish/cord/carry_vigour"])
            self.assertEqual(rows["/fish/cord/carry_steer"]["status"], "pass")
        bare = {r["want"]: r for r in clash.clashes(self.sheet, lower.lower_twowant(self.sheet, self.bare)[0])}
        lo, hi = bare["/fish/cord/carry_vigour"]["ranges"][0]
        self.assertLess(lo, 0.8)

    def test_gain_without_where_is_refused(self):
        import copy
        plan = copy.deepcopy(self.adapted)
        next(ln for ln in plan["lines"] if ln["want"].endswith("carry_steer"))["by"][-1].pop("where")
        with self.assertRaises(lower.Gap):
            lower.lower_twowant(self.sheet, plan)


if __name__ == "__main__":
    unittest.main()


class FishFromPlan(unittest.TestCase):
    """the lowered v2 fish (volumes/held/fish_twowant2.json) against the hand fish it was described from"""

    @classmethod
    def setUpClass(cls):
        import json
        from .strip import ROOT
        cls.held = json.loads((ROOT/"volumes"/"held"/"fish_twowant2.json").read_bytes())

    @unittest.skipUnless(__import__("importlib").util.find_spec("torch"), "no torch")
    def test_board_is_the_hand_fish(self):
        """against water/twowant.py TwoWantFish (shared_wave, brain 2, 1x) in float64, head included (the
        Seer: bearing_s2 mirror ring, steer_s2; vigour threshold on the eye's peak): 3 food paths x 400 ticks,
        food wandering round the ring and gone for 80 ticks. The Seer rounds its eye input to float32, so the
        board is fed the same rounded values; its ring phases are taken in float64."""
        import sys
        import numpy as np
        import torch
        from .strip import ROOT
        for d in ("water", "library"):
            sys.path.insert(0, str(ROOT/d))
        import twowant as TW
        import vision as VI
        runner = MixedRunner(api.build(self.held)["payload"]["board"])
        old = torch.get_default_dtype()
        worst = 0.
        for seed in (0, 1, 2):
            fish = TW.TwoWantFish("shared_wave", 2, 1.0, np.random.default_rng(0))   # built in float32, as exported
            torch.set_default_dtype(torch.float64)
            try:
                for st in (fish.clock.st, fish.wave.st, fish.cord.st):
                    for k, v in list(vars(st).items()):
                        if torch.is_tensor(v) and v.is_floating_point():
                            setattr(st, k, v.double())
                for obj, k in ((fish, "c_prev"), (fish, "head"), (fish.clock, "h"), (fish.clock, "prev"),
                               (fish.wave, "h"), (fish.cord, "h"), (fish.seer, "m")):
                    setattr(obj, k, getattr(obj, k).double())
                for r in (fish.seer.eye, fish.seer.eyem, fish.seer.st):
                    for a in ("W", "gin", "ro", "c", "bias", "A", "h"):
                        setattr(r, a, getattr(r, a).double())
                fish.seer.ph = 2*math.pi*torch.arange(12, dtype=torch.float64)/12
                runner.reset()
                rng, L, ang = np.random.default_rng(seed), fish.clock.L, 0.
                for t in range(400):
                    ang += rng.normal(0, .15)
                    eye = (VI.ring_eyes(np.zeros(2), 0., np.array([[3*math.cos(ang), 3*math.sin(ang)]]), 12)
                           if not 150 < t < 230 else np.zeros(12))
                    want = fish.step(eye)
                    kick = [math.sin(math.pi*t/L), 0.] if t < L else [0., 0.]
                    got = runner.step(dict(**{f"eye{k}": float(np.float32(eye[k])) for k in range(12)},
                                           kick=kick, closed=float(t >= L)))
                    worst = max(worst, max(abs(got[f"bend{k}"] - float(want[k])) for k in range(12)))
            finally:
                torch.set_default_dtype(old)
        self.assertLess(worst, 1e-12)
