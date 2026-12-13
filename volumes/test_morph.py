"""Compiler and live transfer tests. Run python -S -m unittest volumes.test_morph."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from . import artifacts as api, engine, genome, morph


def clock(layout, period=8):
    return genome.variant(genome.gene(f"Flash every {period} ticks"), layout)[2]


def delay_fixture():
    # Two readers of the same input warm up at different times with unequal fills.
    spec = genome.spec({"sum": genome.node("add",
        {"from": "@x", "delay": 1, "initial": 2},
        {"from": "@x", "delay": 3, "initial": -1})}, "sum.out")
    spec["modules"]["ring"]["inputs"] = {"x": "scalar"}
    spec["cases"] = [dict(name="warm", ticks=5, inputs={"x": {"default": 0}},
                          checks=[dict(tick=0, port="flash", equals=1)])]
    return api.build(spec)


class SwapTests(unittest.TestCase):
    def test_phase_and_no_replay(self):
        payload = morph.compile_plan(clock("signed"), clock("toggle"))["payload"]
        pair = morph.LivePair(payload)
        closed = {"open": False}
        for _ in range(4):
            pair.step(closed)
        with patch.object(engine.Runner, "step", side_effect=AssertionError("replayed during swap")):
            pair.swap()
        self.assertEqual((pair.side, pair.tick), (1, 4))
        self.assertEqual(pair.step(closed), {"flash": "0"})
        self.assertEqual(morph.LivePair(payload).step(closed), {"flash": "1"})
        for _ in range(3):
            pair.step(closed)
        pair.swap()
        self.assertEqual((pair.side, pair.tick), (0, 8))
        self.assertEqual(pair.step(closed), {"flash": "1"})

    def test_every_boundary_and_cut(self):
        for period in (8, 12, 16):
            left, right = clock("toggle", period), clock("signed", period)
            plan = morph.compile_plan(left, right, "cut", "beat")
            self.assertIn(f"{4*period+6} swap transitions", api.verify(plan))
            for cut in range(-1, period):
                rows = [{"open": i == cut} for i in range(3*period)]
                reference = list(api.stream(left["payload"], rows))
                for boundary in range(period+1):
                    events = rows[:boundary] + ["swap"] + rows[boundary:]
                    self.assertEqual(list(api.stream(plan["payload"], events)), reference)
                events = [event for row in rows for event in ("swap", row)]
                events.extend(["swap", "swap", None, *rows])
                self.assertEqual(list(api.stream(plan["payload"], events)), reference*2)

    def test_warmup_and_wrap(self):
        artifact = delay_fixture()
        with self.assertRaisesRegex(ValueError, "alphabet"):
            morph.compile_plan(artifact, artifact)
        rows = [{"x": i} for i in (0, 1)]
        plan = morph.compile_plan(artifact, artifact, alphabet=rows)
        trace = [rows[i] for i in (1,0,0,1,1,0,0,0,1,0,1,1)]
        events = [event for row in trace for event in ("swap", row)]
        self.assertEqual(list(api.stream(plan["payload"], events)),
                         list(api.stream(artifact["payload"], trace)))
        with self.assertRaisesRegex(ValueError, "outside verified"):
            list(api.stream(plan["payload"], [{"x": 2}]))

    def test_contract_and_integrity(self):
        a, b = clock("signed"), clock("plain")
        with self.assertRaisesRegex(morph.DifferentBehavior, "tick 8") as caught:
            morph.compile_plan(a, b)
        witness = json.loads(str(caught.exception).split("Shortest input trace ")[1])
        self.assertEqual(witness, [{"open": t == 3} for t in range(9)])
        plan = morph.compile_plan(a, b, alphabet=[{"open": False}])
        with self.assertRaisesRegex(ValueError, "outside verified"):
            list(api.stream(plan["payload"], [{"open": True}]))
        plan["payload"]["tables"][0]["images"]["0"]["age"] = 42
        with self.assertRaisesRegex(ValueError, "checksum"):
            api.verify(plan)
        plan["sha256"] = api.digest(plan["payload"])
        with self.assertRaisesRegex(ValueError, "recompilation"):
            api.verify(plan)
        with self.assertRaisesRegex(ValueError, "Unknown scalar case"):
            morph.compile_plan(a, a, "absent")
        with self.assertRaisesRegex(ValueError, "No toggle fold"):
            clock("toggle", 10)

    def test_evolution(self):
        with TemporaryDirectory() as tmp:
            for period in (8, 12, 16):
                parent = Path(tmp)/str(period)
                child = parent/"child"
                genome.save_growth(parent, *genome.variant(genome.gene(f"Flash every {period} ticks"), "toggle"))
                report = genome.evolve(parent, child)
                self.assertEqual(report["selected"], "signed")
                self.assertEqual(report["before"] - report["after"], 3)
                self.assertFalse(report["trials"][0]["equivalent"])
                self.assertEqual(genome.evolve(child, child/"keep")["selected"], "ancestor")
                self.assertFalse((child/"keep"/"morph.json").exists())
                self.assertEqual(api.read(child/"circuit.json"), api.read(child/"keep"/"circuit.json"))

    def test_cli(self):
        def cli(*args, data="", ok=True):
            result = subprocess.run([sys.executable, "-S", "-m", "volumes", *args],
                                    input=data, text=True, capture_output=True)
            self.assertEqual(result.returncode == 0, ok, result.stderr)
            return result.stdout if ok else result.stderr

        with TemporaryDirectory() as tmp:
            parent, child, plain = [Path(tmp)/k for k in ("parent", "child", "plain")]
            cli("grow", "Flash every 8 ticks", "--variant", "toggle", "--out", parent)
            cli("grow", "Flash every 8 ticks", "--variant", "plain", "--out", plain)
            cli("evolve", parent, "--out", child)
            a, b = parent/"circuit.json", child/"circuit.json"
            self.assertIn("9 shared", cli("compare", a, b))
            target = Path(tmp)/"plan.json"
            self.assertIn("tick 8", cli("morph", a, plain/"circuit.json", "--out", target, ok=False))
            self.assertFalse(target.exists())
            cli("morph", a, b, "--out", target)
            self.assertEqual(api.read(target), api.read(child/"morph.json"))
            self.assertIn("38 swap", cli("verify", target))
            data = '{"open":false}\n'
            rows = cli("run", target, data=data*4 + '"swap"\n' + data*5 + 'null\n' + data)
            self.assertEqual("".join(json.loads(s)["flash"] for s in rows.splitlines()), "1000000011")
