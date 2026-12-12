"""The generic strip kernel: every exported shelf part compiles and replays its school runtime.

Runs with the standard library only (python -S -m unittest volumes.test_strip)."""
import copy
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from . import artifacts as api
from . import strip

HERE = Path(__file__).resolve().parent
EXPORTS = sorted(strip.OUT.glob("*.weights.json"))


def part_of(path):
    data = json.loads(path.read_bytes())
    return data["id"], data["density"]


class StripKernel(unittest.TestCase):
    def test_every_export_replays_its_school(self):
        self.assertGreaterEqual(len(EXPORTS), 50)
        for path in EXPORTS:
            pid, density = part_of(path)
            with self.subTest(part=pid):
                artifact = api.build(strip.unit_descriptor(pid, density))
                message = api.verify(json.loads(api.encode(artifact)))
                self.assertIn("replayed against its school runtime", message)

    def test_replay_is_not_trivial(self):
        # Probe drives must move every part's output; a dead export would replay zeros.
        for path in EXPORTS:
            pid, density = part_of(path)
            with self.subTest(part=pid):
                ref = strip.replay(dict(kernel="strip", id=pid, density=density))
                drive = next(c for c in ref["cases"] if c["name"] == "drive")
                values = [abs(v) for t in drive["ticks"]
                          for v in (t["outputs"]["out"] if isinstance(t["outputs"]["out"], list)
                                    else [t["outputs"]["out"]])]
                self.assertGreater(max(values), 1e-3)

    def test_strip_relay_board_matches_hand_relay(self):
        # Same checkpoint through the generic kernel and the old hand-written one.
        # The two exports round float32 weights on different torch builds: agree to 1e-6.
        from .portable import FieldRunner
        board = api.build(api.read(HERE/"boards/strip_relay.json"))["payload"]["board"]
        runner = FieldRunner(board)
        for case in api.read(HERE/"boards/relay.replay.json")["cases"]:
            runner.reset()
            for tick in case["ticks"]:
                out = runner.step(tick["inputs"])
                for port, value in tick["outputs"].items():
                    self.assertAlmostEqual(out[port], value, delta=1e-6)

    def test_changed_checkpoint_is_refused(self):
        exported = json.loads((strip.OUT/"relay_avg_s3.d1.weights.json").read_bytes())
        with tempfile.TemporaryDirectory() as temp:
            old_out, old_parts = strip.OUT, strip.PARTS
            try:
                strip.OUT = strip.PARTS = Path(temp)
                bad = copy.deepcopy(exported)
                bad["source_sha256"] = "0"*64
                (Path(temp)/"relay_avg_s3.d1.weights.json").write_text(json.dumps(bad))
                shutil.copy(old_parts/"relay_avg_s3.pt", Path(temp)/"relay_avg_s3.pt")
                with self.assertRaisesRegex(ValueError, "checkpoint changed"):
                    strip.load(dict(kernel="strip", id="relay_avg_s3", density=1))
            finally:
                strip.OUT, strip.PARTS = old_out, old_parts

    def test_port_types_are_checked(self):
        spec = strip.unit_descriptor("gate_flee_es_v2_s1")   # arrow inputs, dip output
        spec["modules"]["unit"]["outputs"]["out"]["type"] = "arrow64"
        with self.assertRaisesRegex(ValueError, "expected arrow64, found dip64"):
            api.build(spec)

    def test_unknown_part_and_density(self):
        with self.assertRaisesRegex(ValueError, "No strip export"):
            strip.load(dict(kernel="strip", id="relay_avg_s3", density=3))
        with self.assertRaisesRegex(ValueError, "Invalid part id"):
            strip.load(dict(kernel="strip", id="../relay", density=1))

    @unittest.skipUnless(shutil.which(os.environ.get("CXX", "c++")), "no C++ compiler")
    def test_native_mixed_widths(self):
        from .native_board import NativeHandle, build
        payload = api.build(strip.unit_descriptor("gate_flee_es_v2_s1"))["payload"]
        with tempfile.TemporaryDirectory() as temp:
            path = build(payload["board"], Path(temp)/"brain.so")
            self.assertLess(api.field_replay(payload, NativeHandle(payload["board"], 1, path=path)), 1e-10)


if __name__ == "__main__":
    unittest.main()
