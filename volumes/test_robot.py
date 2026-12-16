"""Offline checks for the genome, scalar artifact, twin and BOLT worker."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from . import artifacts as api
from .robot import compile_robot

ROOT = Path(__file__).resolve().parents[1]


def example(body="frankenbolt"):
    return api.read(ROOT / "volumes/robots" / (body + ".json"))


def replay(dna, rows):
    return list(api.stream(compile_robot(dna)["payload"], rows))


class RobotShelf(unittest.TestCase):
    def test_retained_turn(self):
        dna = example()
        rows = [dict(x_m=3 if t == 3 else 1, park=t == 8) for t in range(17)]
        trace = replay(dna, rows + [None, rows[0]])
        expected = ["18/25"] + ["0"] * 15 + ["-18/25", "18/25"]
        self.assertEqual([r["drive_mps"] for r in trace], expected)
        dna["genes"][2]["inputs"]["set"] = False
        with self.assertRaisesRegex(ValueError, "[Tt]ick 16"):
            compile_robot(dna)
        dna["cases"][0]["checks"][-1]["equals"] = "18/25"
        changed = replay(dna, rows + [None, rows[0]])
        self.assertEqual([i for i, pair in enumerate(zip(trace, changed)) if pair[0] != pair[1]], [16])
        self.assertEqual(changed[16]["drive_mps"], "18/25")

    def test_strict_bounds(self):
        x = ["121/50", "2421/1000", "19/50", "379/1000"]
        rows = [dict(x_m=x[i//8] if i % 8 == 0 else 1, park=False) for i in range(25)]
        self.assertEqual([r["drive_mps"] for r in replay(example(), rows)[::8]],
                         ["18/25", "-18/25", "-18/25", "18/25"])

    def test_reject(self):
        for source in ("roll.speed", "@x_m", "@park", "truth.contact", "wheels.left", 1):
            with self.subTest(source=source), self.assertRaises(ValueError):
                dna = example("bolt_direct")
                dna["genes"][-1]["inputs"]["drive"] = source
                compile_robot(dna)
        dna = example()
        dna["genes"][4]["inputs"]["drive"] = "brake.drive"
        with self.assertRaisesRegex(ValueError, "cycle"):
            compile_robot(dna)
        dna = example("bolt_direct")
        dna["genes"][-1]["params"]["limit"] = 256
        with self.assertRaises(ValueError):
            compile_robot(dna)

    def test_steering(self):
        for reverse, pair in [(False, [-12, 12]), (True, [12, -12])]:
            dna = example("bolt_direct")
            dna["genes"][3]["inputs"]["reverse"] = reverse
            dna["genes"][-1]["inputs"] = {"drive": 0, "turn": "push.drive"}
            checks = dna["cases"][0]["checks"] = []
            for side, expected in zip(("left", "right"), pair):
                checks.append(dict(port=side, tick=0, equals=expected))
            dna["genes"].reverse()
            self.assertEqual(replay(dna, [{"x_m": 0}])[0], dict(left=str(pair[0]), right=str(pair[1])))

    def test_twin_and_worker(self):
        with tempfile.TemporaryDirectory() as tmp:
            for body in ("frankenbolt", "bolt_direct"):
                path = Path(tmp) / (body + ".json")
                subprocess.run([sys.executable, "-m", "volumes", "robot",
                                f"volumes/robots/{body}.json", "--out", path], cwd=ROOT, check=True)
                api.verify(api.read(path))
                frozen = ROOT / "volumes/robots" / f"{body}.compiled.json"
                self.assertEqual(api.read(path), api.read(frozen))
                if body == "frankenbolt":
                    subprocess.run(["node", "sphero/check_robot.mjs", path], cwd=ROOT, check=True)
                    continue
                frames = [dict(frame=t, sample=dict(position=[x, 0])) for t, x in enumerate(
                    [0, 0, 0, .3] + [0]*15 + [-.3] + [0]*13)]
                worker = subprocess.run(
                    ["node", "sphero/controller-worker.mjs", "sphero/robot-controller.mjs", "deploy"],
                    cwd=ROOT, env=dict(os.environ, BOLT_ROBOT_ARTIFACT=str(path)),
                    input="".join(json.dumps(f)+"\n" for f in frames),
                    capture_output=True, text=True, check=True, timeout=10)
                ready, *commands = map(json.loads, worker.stdout.splitlines())
                self.assertEqual(ready, {"ready": True})
                self.assertEqual(commands, [dict(left=v, right=v) for v in
                                            [12] + [0]*15 + [-12] + [0]*15 + [12]])
