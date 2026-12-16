"""Conformance checks for the descriptor compiler and exact executor."""

from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import unittest

from engine import Compiler, Link, execute, schedule
from schedule_report import analyze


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
    def test_schedule_report_tracks_weighted_join_after_pruning(self):
        program = Compiler(descriptor("insulation")).build(prune_dead=True)
        costs = {"copy": 1, "add": 1, "mul": 1, "root/right/leak": 20}
        report = analyze(program, costs)
        self.assertEqual(report["serial_work"], 33)
        self.assertEqual(report["critical_path_cost"], 24)
        self.assertEqual(report["critical_path"], [
            "root/right/@other", "root/right/leak", "root/right/sum",
            "root/right/gain", "root/right/result"])
        self.assertEqual(report["nodes"]["root/right/@other"]["predecessors"], [])
        self.assertEqual(set(report["nodes"]["root/right/sum"]["predecessors"]),
                         {"root/right/leak", "root/right/keep"})
        with self.assertRaisesRegex(ValueError, "cost"):
            analyze(program, {"copy": 1})

    def test_schedule_report_handles_empty_tick(self):
        report = analyze({"steps": [], "names": []})
        self.assertEqual(report["critical_path_cost"], 0)
        self.assertEqual(report["levels"], [])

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

    def test_latch_graph_retains_named_delayed_connections(self):
        compiler = Compiler(descriptor("latch"))
        graph = compiler.elaborate()
        self.assertEqual(graph.outputs["held"], "root/!held")
        self.assertEqual(graph.types["root/state/@set"], "flag")
        self.assertEqual(graph.nodes["root/state/@set"], ("copy", (Link("root/pulse", 1, False),)))
        self.assertEqual(graph.nodes["root/state/bit"][1][0], Link("root/state/bit", 1, False))
        self.assertEqual(compiler.build(), schedule(graph))

    def test_pruning_preserves_latch_and_delayed_producer(self):
        spec = descriptor("latch")
        expected = (
            [False, True, True, False, False, False, False, True, True],
            [False, False, False, False, False, False, False, True, True],
        )
        original = execute(spec)["runs"]
        pruned = execute(spec, prune_dead=True)["runs"]
        for before, after, trace in zip(original, pruned, expected, strict=True):
            self.assertEqual(after["trace"], [[value] for value in trace])
            self.assertEqual(after["trace"], before["trace"])
            full, smaller = before["program"], after["program"]
            self.assertEqual(full["depth"], 6)
            self.assertEqual(smaller["depth"], 2)
            self.assertEqual(smaller["inputs"], full["inputs"])
            self.assertEqual(smaller["names"], [port for port in full["names"] if port != "root/unused"])
            self.assertIn("root/pulse", smaller["names"])
            self.assertIn("root/state/bit", smaller["names"])
            self.assertEqual(len(smaller["steps"]), len(full["steps"]) - 1)

    def test_pruning_rejects_a_cycle_in_an_unused_branch(self):
        spec = descriptor("latch")
        spec["modules"]["bench"]["nodes"]["unused"]["inputs"][0] = "unused.out"
        with self.assertRaisesRegex(ValueError, "cycle"):
            execute(spec, prune_dead=True)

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
