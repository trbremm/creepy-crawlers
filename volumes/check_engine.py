"""Conformance checks for the descriptor compiler and exact executor."""

from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import unittest

from engine import execute


HERE = Path(__file__).resolve().parent


def descriptor(name):
    return json.loads((HERE / "examples" / f"{name}.json").read_text())


def direct_reflex(delay, blocked, sign):
    """Reference equation independent of descriptor compilation and execution."""
    motion = []
    trace = []
    x, armed = Fraction(0), True
    for tick in range(120):
        stimulus = 4 * sign if tick == 0 else 0
        returned = -motion[tick - delay] if tick >= delay else 0
        if returned:
            armed = False
        elif stimulus:
            armed = True
        gain = Fraction(9, 8) if armed else Fraction(1, 2)
        x = max(-12, min(12, gain * x + stimulus + returned))
        action = 8 if x >= 8 else -8 if x <= -8 else 0
        realized = action if not blocked or tick >= 40 else 0
        motion.append(realized)
        trace.append(dict(trace=str(x), action=str(action), realized=str(realized),
                          returned=str(returned), armed=armed))
    return trace


class EngineTests(unittest.TestCase):
    def test_reflex_matches_independent_loop(self):
        result = execute(descriptor("reflex"))
        conditions = ((1, False, 1), (3, False, 1), (1, True, -1))
        for compiled, (delay, blocked, sign) in zip(result["runs"], conditions, strict=True):
            expected_rows = direct_reflex(delay, blocked, sign)
            outputs = compiled["program"]["outputs"]
            expected = [[frame[k] for k in outputs] for frame in expected_rows]
            self.assertEqual(compiled["trace"], expected)
            self.assertNotIn("copy", [step[1] for step in compiled["program"]["steps"]])

    def test_insulation_is_exact(self):
        d = execute(descriptor("insulation"))
        self.assertEqual(d["runs"][0]["trace"], [["1", "-1"]] * 13)
        self.assertEqual(d["runs"][1]["trace"][-1], ["282429536481/68719476736"] * 2)

    def test_wrong_port_type(self):
        d = descriptor("reflex")
        d["modules"]["bench"]["nodes"]["plant"]["inputs"]["enabled"] = "@stimulus"
        with self.assertRaisesRegex(ValueError, "expected flag"):
            execute(d)

    def test_same_tick_cycle_through_child_module(self):
        d = descriptor("reflex")
        d["cases"][0]["parameters"] = {"return_ticks": 0}
        with self.assertRaisesRegex(ValueError, "cycle"):
            execute(d)

    def test_bad_socket_and_missing_inputs(self):
        d = descriptor("reflex")
        bad = deepcopy(d)
        bad["modules"]["bench"]["nodes"]["relief"]["inputs"][0]["from"] = "plant.unknown"
        with self.assertRaisesRegex(ValueError, "Unknown socket"):
            execute(bad)
        del d["cases"][0]["inputs"]["enabled"]
        with self.assertRaisesRegex(ValueError, "supply every"):
            execute(d)

    def test_recursive_hierarchy(self):
        d = descriptor("reflex")
        d["modules"]["bench"]["nodes"]["recursive"] = {
            "use": "bench", "inputs": {"stimulus": "@stimulus", "enabled": "@enabled"},
        }
        with self.assertRaisesRegex(ValueError, "Recursive module"):
            execute(d)

    def test_overlapping_events(self):
        d = descriptor("reflex")
        d["cases"][2]["inputs"]["enabled"]["at"] = {"10": False}
        with self.assertRaisesRegex(ValueError, "overlap"):
            execute(d)


if __name__ == "__main__":
    unittest.main()
