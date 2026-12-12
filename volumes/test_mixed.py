"""Run python -S -m unittest volumes.test_mixed in a C++17 developer shell."""
import os
import shutil
import unittest
from graphlib import CycleError

from . import artifacts as api, native_board as native
from .mixed_board import MixedRunner, compile_mixed
from .mixed_native import step_batch

SOURCE = api.FLY_REFERENCE.with_name("mixed.json")


def nested():
    spec = api.read(SOURCE)
    nodes = spec["modules"]["flight"]["nodes"]
    nodes["eye"] = {"use": "axis", "inputs": {"d": {"from": "head.out", "delay": 2}}}
    spec["modules"]["axis"] = dict(inputs={"d": "dip64"},
        nodes={"route": dict(op="dip_y", inputs=["@d"])},
        outputs={"out": dict(type="arrow64", source="route.out")})
    nodes["level"]["inputs"][0] = {"from": "level.out", "delay": 1}
    nodes["steady"]["inputs"][1] = {"value": 0}
    return spec


class MixedTests(unittest.TestCase):
    def test_roundtrip(self):
        artifact = api.build(api.read(SOURCE))
        payload = artifact["payload"]
        self.assertEqual(len(payload["part_sha256"]), 2)
        row = payload["cases"][1]["ticks"][0]["inputs"]
        result = list(api.stream(payload, [row, row, None, row]))
        self.assertEqual(result[0], result[2])
        with self.assertRaises(ValueError):
            list(api.stream(payload, [dict(row, signal=[0, 0])]))
        payload["board"]["program"]["steps"][0][0] = -1
        with self.assertRaisesRegex(ValueError, "schedule mismatch"):
            api.verify(artifact)

    def test_implicit_axis(self):
        spec = api.read(SOURCE)
        spec["modules"]["flight"]["nodes"]["lean"]["inputs"][0] = "head.out"
        with self.assertRaisesRegex(ValueError, "expected arrow64, found dip64"):
            compile_mixed(spec)

    def test_wrong_axis(self):
        spec = api.read(SOURCE)
        spec["modules"]["flight"]["nodes"]["eye"]["op"] = "dip_y"
        with self.assertRaisesRegex(ValueError, "port lean"):
            api.build(spec)

    def test_cycle(self):
        spec = api.read(SOURCE)
        spec["modules"]["flight"]["nodes"]["lean"]["inputs"][0] = "lean.out"
        with self.assertRaises(CycleError):
            compile_mixed(spec)

    @unittest.skipUnless(shutil.which("cl" if os.name == "nt" else os.getenv("CXX", "c++")),
                         "requires a C++17 compiler")
    def test_native_batch(self):
        cases = api.read(SOURCE.with_name("mixed.replay.json"))["cases"]
        for spec in (api.read(SOURCE), nested()):
            board = compile_mixed(spec)
            a, b = MixedRunner(board), MixedRunner(board)
            handle = native.NativeHandle(board, 2, path=native.build(board))
            self.assertEqual(handle.shape, (2, 15))
            self.assertEqual(handle.output_shape, (2, 11))
            for _ in range(2):
                handle.reset()
                a.reset()
                b.reset()
                for quiet, pulse in zip(*[c["ticks"] for c in cases], strict=True):
                    rows = [quiet["inputs"], pulse["inputs"]]
                    observed = step_batch(handle, rows)
                    for actual, runner, row in zip(observed, (a, b), rows):
                        expected = runner.step(row)
                        for key, (_, kind) in board["program"]["outputs"].items():
                            for x, y in zip(api.vector(expected[key], kind, key),
                                            api.vector(actual[key], kind, key)):
                                self.assertAlmostEqual(x, y, delta=api.TOLERANCE)
