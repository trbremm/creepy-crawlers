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


if __name__ == "__main__":
    unittest.main()
