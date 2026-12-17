import json
from pathlib import Path
import unittest

from .flow import EXAMPLE, batches, plan, route, spectrum, table
from .flow_replay import run


class FlowTests(unittest.TestCase):
    def test_address(self):
        names, y = table(EXAMPLE)
        w, power = spectrum(y)
        self.assertEqual(w[1], 0)
        self.assertEqual(power[7]-power[6], 32)
        cost, tree = plan(names, y)
        self.assertEqual(cost, 2)
        for i, selected in enumerate(("left", "right")):
            path = []
            replies = {"index": i, selected: 1}
            self.assertEqual(route(tree, lambda n: path.append(n) or replies[n]), 1)
            self.assertEqual(path, ["index", selected])

    def test_constant_and_parity(self):
        self.assertEqual(plan(*table("a | !a")), (0, 1))
        self.assertEqual(plan(*table("!(a == b)"))[0], 2)
        with self.assertRaises(ValueError):
            table("1")
        with self.assertRaises(ValueError):
            table("a & )")

    def test_shared_replies(self):
        _, tree = plan(*table(EXAMPLE))
        calls = []
        self.assertEqual(batches(tree, lambda ns: calls.append(ns) or dict.fromkeys(ns, 1), 2), 1)
        self.assertEqual(calls, [("index", "left"), ("right",)])
        with self.assertRaises(ValueError):
            batches(tree, lambda ns: {}, 1)
        with self.assertRaises(ValueError):
            batches(tree, lambda ns: {}, 0)

    def test_replay(self):
        report = run()
        self.assertEqual(json.loads(json.dumps(report)),
                         json.loads(Path(__file__).with_name("flow.json").read_bytes()))
        self.assertNotIn("lookahead", report["cube"]["suboptimal_masks"])
        self.assertEqual(report["archive"]["routes"]["lookahead"]["changed"], 0)
        self.assertEqual(report["scaled"][8]["batches"][1], dict(width=3, rounds=2, reads=4))
        failure = report["four_bit_mask_322"]
        self.assertGreater(failure["lookahead"][0], failure["optimal"][0])
