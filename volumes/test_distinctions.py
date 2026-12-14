"""Run with python -m unittest volumes.test_distinctions."""
import json
from importlib.util import find_spec
from pathlib import Path
import unittest
from unittest.mock import patch

from .distinctions import Analysis, forecast
from .engine import Runner

ROOT = Path(__file__).parent


def read(name):
    folder = "observers" if name.endswith("_observer") else "examples"
    return json.loads((ROOT / folder / (name+".json")).read_text())


@unittest.skipUnless(find_spec("sympy") and find_spec("numpy"), "optional predictor dependencies")
class StaticForecast(unittest.TestCase):
    def setUp(self):
        self.desc = read("smooth_memory")
        self.spec = read("smooth_observer")

    def test_no_execution_or_expected_values(self):
        self.desc["cases"] = []
        with patch.object(Runner, "step", side_effect=AssertionError):
            prediction = forecast(self.desc, self.spec)
        self.assertEqual(prediction["restoring"], 2)
        self.assertEqual(prediction["predictions"][0]["ticks"], [42, 42])
        self.assertIsNone(prediction["predictions"][2]["ticks"])

    def test_zero_slope_of_drift_is_inconclusive(self):
        self.spec["constants"]["gain"] = 1
        self.assertEqual(Analysis(self.desc, self.spec).summary()["restoring"], 1)
        self.spec["parameters"] = {"brake": 0}
        result = Analysis(self.desc, self.spec).summary()
        self.assertEqual(result["fixed"], "continuum")
        self.assertEqual(result["restoring"], 0)

    def test_resolution_and_gap_boundary(self):
        self.spec["radius"] = "4/5"
        model = Analysis(self.desc, self.spec)
        self.assertEqual(model.summary()["distinguishable"], 1)
        self.assertIsNone(model.separation("1/10", "8/5")["ticks"])
        self.assertEqual(model.separation("9/10", "8/5")["ticks"], [0, 0])

    def test_three_restoring_two_visible(self):
        desc, spec = read("three_resting_states"), read("three_observer")
        self.assertEqual(forecast(desc,spec)["distinguishable"], 3)
        spec["output"] = "power"
        result = forecast(desc,spec)
        self.assertEqual((result["restoring"], result["distinguishable"]), (3, 2))
        self.assertTrue(all(v["ticks"] is None for v in result["opposite_pairs"]))

    def test_out_of_scope(self):
        for gain in (-1, 2):
            with self.assertRaisesRegex(ValueError, "self-map"):
                Analysis(self.desc, dict(self.spec, constants={"gain": gain}))
        with self.assertRaisesRegex(ValueError, "outside"):
            Analysis(self.desc, self.spec).predict("11/10")
        self.desc["modules"]["loop"]["nodes"]["echo"]["inputs"][0]["delay"] = 2
        with self.assertRaisesRegex(ValueError, "one-tick"):
            Analysis(self.desc, self.spec)

    def test_frozen_windows(self):
        with patch.object(Runner, "step", side_effect=AssertionError):
            for case in json.loads((ROOT/"results/distinctions_pairs.json").read_text()):
                result = forecast(read(case["name"]), case["spec"])
                self.assertEqual(result["opposite_pairs"], case["result"])

    def test_recover_three_states_after_a_disturbance(self):
        from .engine import Compiler
        program = Compiler(read("three_resting_states")).build()
        slot = program["inputs"]["kick"][0]
        for rest in (-.8, 0., .8):
            for kick in (-.05, .05):
                runner = Runner.from_program(program)
                for _, _, args in runner.steps:
                    args[:] = [(s, d, float(v)) for s, d, v in args]
                for t in range(2500):
                    signal = rest if t == 0 else kick if t == 1 else 0
                    y, _ = runner.step([(slot, signal)], encode_output=False)
                self.assertAlmostEqual(y, rest, places=10)
