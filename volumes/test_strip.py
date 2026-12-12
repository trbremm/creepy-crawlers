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


def selections(path):
    """(id, density, out) for each output of an export: out is None for one-output parts."""
    data = json.loads(path.read_bytes())
    return [(data["id"], data["density"], o) for o in data.get("out_slices", [None])]


class StripKernel(unittest.TestCase):
    def test_every_export_replays_its_school(self):
        self.assertGreaterEqual(len(EXPORTS), 50)
        for pid, density, out in (sel for path in EXPORTS for sel in selections(path)):
            with self.subTest(part=pid, out=out):
                artifact = api.build(strip.unit_descriptor(pid, density, out))
                message = api.verify(json.loads(api.encode(artifact)))
                self.assertIn("school runtime", message)

    def test_replay_is_not_trivial(self):
        # Probe drives must move every part's output; a dead export would replay zeros.
        for pid, density, out in (sel for path in EXPORTS for sel in selections(path)):
            with self.subTest(part=pid, out=out):
                ref = strip.replay(dict(kernel="strip", id=pid, density=density,
                                        **({} if out is None else {"out": out})))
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


class StripMixed(unittest.TestCase):
    SOURCE = HERE/"boards/strip_mixed.json"

    def test_three_parts_by_name(self):
        artifact = api.build(api.read(self.SOURCE))
        self.assertIn("3 parts replayed against their school runtime", api.verify(json.loads(api.encode(artifact))))
        self.assertEqual(sorted(artifact["payload"]["part_replay"]), ["add", "invert", "relay"])

    def test_unused_and_reserved_names(self):
        from .mixed_board import compile_mixed
        spec = api.read(self.SOURCE)
        spec["parts"]["spare"] = dict(spec["parts"]["relay"])
        with self.assertRaisesRegex(ValueError, "unused"):
            compile_mixed(spec)
        spec = api.read(self.SOURCE)
        spec["parts"]["dip_x"] = spec["parts"].pop("relay")
        with self.assertRaisesRegex(ValueError, "reserved"):
            compile_mixed(spec)

    def test_part_types_follow_the_export(self):
        from .mixed_board import compile_mixed
        spec = api.read(self.SOURCE)
        spec["modules"]["difference"]["nodes"]["sum"]["inputs"][0] = "carry.out"   # dip into an arrow port
        with self.assertRaisesRegex(ValueError, "expected arrow64, found dip64"):
            compile_mixed(spec)

    @unittest.skipUnless(shutil.which(os.environ.get("CXX", "c++")), "no C++ compiler")
    def test_native_batch(self):
        from .mixed_native import step_batch
        from .native_board import NativeHandle, build
        payload = api.build(api.read(self.SOURCE))["payload"]
        board = payload["board"]
        with tempfile.TemporaryDirectory() as temp:
            handle = NativeHandle(board, 2, path=build(board, Path(temp)/"brain.so"))
            runners = [api.field_runner(board), api.field_runner(board)]
            drive, steps = [c["ticks"] for c in payload["cases"] if c["name"] in ("drive", "steps")]
            for a, b in zip(drive, steps):
                rows = [a["inputs"], b["inputs"]]
                for got, runner, row in zip(step_batch(handle, rows), runners, rows):
                    want = runner.step(row)
                    for key, (_, kind) in board["program"]["outputs"].items():
                        for x, y in zip(api.vector(want[key], kind, key), api.vector(got[key], kind, key)):
                            self.assertAlmostEqual(x, y, delta=api.TOLERANCE)


class Geometry(unittest.TestCase):
    SOURCE = HERE/"boards/strip_glue.json"

    def test_operations(self):
        from .mixed_board import geometry
        close = lambda a, b: all(abs(x-y) < 1e-15 for x, y in zip(a, b))
        self.assertTrue(close(geometry("rotate", [(1., 0.), (0., 2.)]), (0., 1.)))       # quarter turn; |u| ignored
        self.assertTrue(close(geometry("rotate", [(.3, -.2), (0., 0.)]), (.3, -.2)))     # atan2(0, 0) = 0
        self.assertEqual(geometry("mirror_y", [(.3, -.2)]), (.3, .2))
        self.assertEqual(geometry("scale", [(.5, -.25), -2.]), (-1., .5))
        self.assertEqual(geometry("scale", [(.5, -.25), (0., 0.)]), (0., -0.))           # a zero gain literal
        self.assertEqual(geometry("clip_dip", [(1.7, 0.), 1.]), (1., 0.))
        self.assertEqual(geometry("y_of", [(.3, -.2)]), (-.2, 0.))
        self.assertEqual(geometry("pack", [(.3, 0.), (-.2, 0.)]), (.3, -.2))
        self.assertEqual(geometry("shift", [(.25, -.5), .5]), (.75, 0.))
        self.assertEqual(geometry("shift_dip", [(.25, 0.), -.5]), (-.25, 0.))
        self.assertEqual(geometry("clip", [(.7, -.9), .5]), (.5, -.5))
        self.assertEqual(geometry("scale_xy", [(.5, .5), 2., -4.]), (1., -2.))

    def test_brake_board_computes_g_v(self):
        # Clip g, angle cell, twist the heading both ways, add, halve: about g v, three ticks late for g.
        payload = api.build(api.read(self.SOURCE))["payload"]
        drive = next(c for c in payload["cases"] if c["name"] == "drive")["ticks"]
        err = []
        for k in range(6, len(drive)):
            g = max(-1., min(1., drive[k-3]["inputs"]["g"]))
            h, o = drive[k-1]["inputs"]["heading"], drive[k]["outputs"]["eye"]
            err.append((o[0]-g*h[0])**2 + (o[1]-g*h[1])**2)
        self.assertLess((sum(err)/len(err))**.5, 0.02)

    def test_gains_are_literals(self):
        from .mixed_board import compile_mixed
        spec = api.read(self.SOURCE)
        spec["modules"]["brake"]["inputs"]["k"] = "gain"
        spec["modules"]["brake"]["nodes"]["eye"]["inputs"][1] = "@k"
        with self.assertRaisesRegex(ValueError, "literal value"):
            compile_mixed(spec)

    @unittest.skipUnless(shutil.which(os.environ.get("CXX", "c++")), "no C++ compiler")
    def test_native(self):
        from .native_board import NativeHandle, build
        payload = api.build(api.read(self.SOURCE))["payload"]
        with tempfile.TemporaryDirectory() as temp:
            path = build(payload["board"], Path(temp)/"brain.so")
            self.assertLess(api.field_replay(payload, NativeHandle(payload["board"], 1, path=path)), 1e-10)


class StandBoard(unittest.TestCase):
    """The biped's Stand glue (biped/brain.py Stand.__call__) rebuilt in the wiring: the adder inputs
    must equal Stand's formulas, written out again here, to rounding."""
    SOURCE = HERE/"boards/strip_stand.json"

    def test_glue_matches_stand(self):
        payload = api.build(api.read(self.SOURCE))["payload"]
        KA, KAV, KT, KTD, P0, KK, KKD, Q, KS, IN = 1.2, 0.4, 3.0, 0.3, 0.0, 3.0, 0.2, -0.05, 1.0, 0.25
        clip = lambda v: [max(-.5, min(.5, IN*x)) for x in v]
        worst = 0.
        for case in payload["cases"]:
            prev_o0 = [0., 0.]
            for tick in case["ticks"]:
                s, out = tick["inputs"], tick["outputs"]
                knee, kneed, spread = s["knee"], s["kneed"], s["spread"]
                want = {"in_a0": clip([-KA*s["lean"], KT*(P0-s["pitch"])]),
                        "in_b0": clip([-KAV*s["comv"], -KTD*s["pitchd"]]),
                        "in_a1": clip([KK*(Q-k) for k in knee]), "in_b1": clip([-KKD*k for k in kneed]),
                        "in_a2": clip([.5*prev_o0[1]/IN]*2), "in_b2": clip([KS*x for x in spread])}
                for key, value in want.items():
                    worst = max(worst, *(abs(a-b) for a, b in zip(out[key], value)))
                prev_o0 = [IN*x for x in out["o0"]]   # Stand keeps the raw adder output
        self.assertLess(worst, 1e-12)


def unit_runner(pid, out):
    from .portable import FieldRunner
    return FieldRunner(api.strip_unit(strip.load(dict(kernel="strip", id=pid, density=1, out=out))))


# One millipede segment's leg pair on leg_s3 (library/school.py leg_rollout). Kept here, not in
# boards/: leg_s3 has summed links, so a shipped board on it fails the shelf door (owner D1, 12-12).
LEGS = json.loads('{"version":1,"description":"One segment\'s leg pair of the millipede (library/school.py leg_rollout, walk/milli.py) as a wiring file: the shelf leg cell has two outputs (swing speed on slice 1, lift speed on slice 2), one node per output and leg. The right leg reads (wave, steer) through a half turn; the pose field is (swing angle / AMAX, 2 lift - 1) with AMAX = 0.6 (walk/crawl.py). The wave generator and the body stay outside. leg_s3 is a summed part that holds at 1x only.","parts":{"swing":{"kernel":"strip","id":"leg_s3","density":1,"out":1},"lift":{"kernel":"strip","id":"leg_s3","density":1,"out":2}},"entry":"legs","modules":{"legs":{"parameters":{"INV_AMAX":"5/3"},"inputs":{"wave":"dip64","steer":"dip64","angle_l":"dip64","lift_l":"dip64","angle_r":"dip64","lift_r":"dip64"},"nodes":{"ws":{"op":"pack","inputs":["@wave","@steer"]},"ws_r":{"op":"scale","inputs":["ws.out",{"value":"-1"}]},"a_l":{"op":"scale_dip","inputs":["@angle_l",{"value":{"param":"INV_AMAX"}}]},"h2_l":{"op":"scale_dip","inputs":["@lift_l",{"value":"2"}]},"h_l":{"op":"shift_dip","inputs":["h2_l.out",{"value":"-1"}]},"pose_l":{"op":"pack","inputs":["a_l.out","h_l.out"]},"swing_l":{"op":"swing","inputs":["ws.out","pose_l.out"]},"swing_l_x":{"op":"x_of","inputs":["swing_l.out"]},"lift_l":{"op":"lift","inputs":["ws.out","pose_l.out"]},"lift_l_x":{"op":"x_of","inputs":["lift_l.out"]},"a_r":{"op":"scale_dip","inputs":["@angle_r",{"value":{"param":"INV_AMAX"}}]},"h2_r":{"op":"scale_dip","inputs":["@lift_r",{"value":"2"}]},"h_r":{"op":"shift_dip","inputs":["h2_r.out",{"value":"-1"}]},"pose_r":{"op":"pack","inputs":["a_r.out","h_r.out"]},"swing_r":{"op":"swing","inputs":["ws_r.out","pose_r.out"]},"swing_r_x":{"op":"x_of","inputs":["swing_r.out"]},"lift_r":{"op":"lift","inputs":["ws_r.out","pose_r.out"]},"lift_r_x":{"op":"x_of","inputs":["lift_r.out"]}},"outputs":{"swing_l":{"type":"dip64","source":"swing_l_x.out"},"lift_l":{"type":"dip64","source":"lift_l_x.out"},"swing_r":{"type":"dip64","source":"swing_r_x.out"},"lift_r":{"type":"dip64","source":"lift_r_x.out"}}}}}')


class TwoOutputs(unittest.TestCase):
    """Parts with two out slices (gear, leg): one node per output, each its own instance."""

    def test_output_must_be_chosen(self):
        with self.assertRaisesRegex(ValueError, "choose one"):
            strip.load(dict(kernel="strip", id="leg_s3", density=1))
        with self.assertRaisesRegex(ValueError, "choose one"):
            strip.load(dict(kernel="strip", id="leg_s3", density=1, out=0))
        self.assertEqual(strip.load(dict(kernel="strip", id="leg_s3", density=1, out=2))["out_slice"], 2)
        with self.assertRaisesRegex(ValueError, "choose one"):   # a one-output part names only its own slice
            strip.load(dict(kernel="strip", id="relay_avg_s3", density=1, out=2))

    def test_gear_board_is_the_mirror_pair(self):
        """library/reverse.py pair_run: out = (g(f) + g(mirror f)) / 2, mirror negates every x; k = clip((x+1)/2, 0, 1)."""
        payload = api.build(api.read(HERE/"boards/strip_gear.json"))["payload"]
        worst = 0.
        for case in payload["cases"]:
            cells = {(o, m): unit_runner("gear_avg_s1_r", o) for o in (2, 3) for m in (0, 1)}
            for tick in case["ticks"]:
                f = [tick["inputs"][k] for k in ("eyes", "steer", "feelers", "body")]
                mf = [[-v[0], v[1]] for v in f]
                y = {o: sum(cells[o, m].step({f"x{i}": v for i, v in enumerate(mf if m else f)})["out"][0]
                            for m in (0, 1)) / 2 for o in (2, 3)}
                worst = max(worst, abs(tick["outputs"]["gear"] - y[2]),
                            abs(tick["outputs"]["k"] - min(1., max(0., (y[3]+1)/2))))
        self.assertLess(worst, 1e-12)

    def test_leg_board_feeds_each_leg(self):
        payload = api.build(copy.deepcopy(LEGS))["payload"]
        worst = 0.
        for case in payload["cases"]:
            cells = {(o, s): unit_runner("leg_s3", o) for o in (1, 2) for s in "lr"}
            for tick in case["ticks"]:
                x = tick["inputs"]
                for s, side in (("l", 1.), ("r", -1.)):
                    drive = {"x0": [side*x["wave"], side*x["steer"]],
                             "x1": [x[f"angle_{s}"]/0.6, 2*x[f"lift_{s}"]-1]}
                    for o, name in ((1, "swing"), (2, "lift")):
                        got = tick["outputs"][f"{name}_{s}"]
                        worst = max(worst, abs(got - cells[o, s].step(drive)["out"][0]))
        self.assertLess(worst, 1e-12)

    @unittest.skipUnless(__import__("importlib").util.find_spec("torch"), "no torch")
    def test_gear_board_matches_the_live_cell(self):
        """Against the runtime the reversing bug runs (reverse.pair_run on port.Strip), not the export."""
        import sys
        import torch
        sys.path.insert(0, str(strip.ROOT/"library"))
        import lib
        import port as PT
        import reverse
        p = lib.load("gear_avg_s1_r")
        st = PT.Strip([None if s == "F" else p for s in reverse.LAY])
        for attr in ("W", "base", "A", "fw", "rd"):
            setattr(st, attr, getattr(st, attr).double())
        payload = api.build(api.read(HERE/"boards/strip_gear.json"))["payload"]
        worst = 0.
        old = reverse.MIR
        reverse.MIR = old.double()
        try:
            for case in payload["cases"]:
                h = st.zeros(2).double()
                for tick in case["ticks"]:
                    F = torch.tensor([[[tick["inputs"][k] for k in ("eyes", "steer", "feelers", "body")]]],
                                     dtype=torch.float64)
                    y, h = reverse.pair_run(st, F, 0.0, h)
                    g, k = float(y[0, 0, 0]), float(y[0, 0, 1])
                    worst = max(worst, abs(tick["outputs"]["gear"] - g),
                                abs(tick["outputs"]["k"] - min(1., max(0., (k+1)/2))))
        finally:
            reverse.MIR = old
        self.assertLess(worst, 1e-12)
