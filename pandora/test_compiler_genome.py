"""Cold growth, rejection controls and reuse on different sources."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

from mendel import compiler, research
from pandora import toy
from pandora.test_research_toy import run_js


class CompilerGenome(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.shelf = Path(temp.name)

    def test_cold_then_reuse(self):
        text = toy.read(toy.ROOT / "swarm/sim.py")
        with self.assertRaisesRegex(ValueError, "Missing compiler"):
            research.extract(text, "wrap", compiler=compiler.Compiler(shelf=self.shelf))
        ask = Mock(return_value="direct")
        cold = compiler.Compiler(ask, self.shelf)
        gene = research.extract(text, "wrap", compiler=cold)
        self.assertIn("operator.mod-2", gene["compiler"])
        self.assertEqual(len(cold.pending), 1)
        self.assertFalse(list(self.shelf.iterdir()))
        for path, content in cold.pending.items():
            path.write_text(content, encoding="utf8")
        warm = compiler.Compiler(ask, self.shelf)
        other = research.extract(toy.read(toy.ROOT / "mendel/heading.py"), "separation", compiler=warm)
        self.assertEqual(gene["compiler"], other["compiler"])
        ask.assert_called_once()
        self.assertFalse(warm.pending)
        # Repeated headings cross both sides of the wrap boundary.
        ports = [[x] for x in (-380, 178, 721, -72, 0, 1000)]
        from mendel.heading import separation
        state = 0
        for row, (x,) in zip(run_js(other, ports), ports, strict=True):
            state = separation(state, x)
            self.assertEqual(row, [state])

    def test_wrong_rule_never_runs(self):
        path = self.shelf / "operator.mod-2.json"
        rule = json.loads(toy.read(compiler.SHELF / path.name))
        # JS remainder is grammatical and wrong on negative dividends.
        rule.update(expression=["rem", 0, 1], family="direct")
        path.write_text(json.dumps(rule))
        with self.assertRaisesRegex(ValueError, "failed replay"):
            compiler.Compiler(shelf=self.shelf).lower("operator.mod", ["1", "2"])
        rule["expression"] = ["untrusted", 0]
        path.write_text(json.dumps(rule))
        with self.assertRaisesRegex(ValueError, "outside"):
            compiler.Compiler(shelf=self.shelf).lower("operator.mod", ["1", "2"])

    def test_unseen_composition_and_unknown_reference(self):
        ask = Mock(return_value="combine")
        session = compiler.Compiler(ask, self.shelf)
        gene = research.extract("def tick(a, x): return np.square(a/2) + math.radians(x)",
                                compiler=session)
        self.assertEqual(set(gene["compiler"]), {"np.square-1", "math.radians-1"})
        rows = run_js(gene, [[90], [0]])
        import math
        self.assertAlmostEqual(rows[1][0], (math.pi/4)**2)
        with self.assertRaisesRegex(ValueError, "No trusted scalar reference"):
            research.extract("def step(s,x): return strange(s,x)", compiler=session)
        self.assertEqual(ask.call_count, 2)
        self.assertFalse(list(self.shelf.iterdir()))

    def test_only_used_constant_requests_growth(self):
        ask = Mock(return_value="direct")
        session = compiler.Compiler(ask, self.shelf)
        gene = research.extract("OTHER=math.atan(2)\nB=math.floor(3.75)\ndef step(a,x): return a+x*B",
                                compiler=session)
        self.assertEqual(list(gene["compiler"]), ["math.floor-1"])
        ask.assert_called_once()
        self.assertEqual(run_js(gene, [[1],[1]]), [[3],[6]])

    def test_bad_plan_or_later_failure(self):
        for response in ("run code", "select"):
            ask = Mock(return_value=response)
            with self.assertRaises(ValueError):
                research.extract("def step(s,x): return np.where(x,s,0)+unknown(s)",
                                 compiler=compiler.Compiler(ask, self.shelf))
            ask.assert_called_once()
            self.assertFalse(list(self.shelf.iterdir()))

    def test_scalar_lead_trace(self):
        source = toy.ROOT / "volumes/leaky_funnel_probe.py"
        with patch("pandora.hive.consult", side_effect=AssertionError):
            for dest, content in toy.generate(source).items():
                self.assertEqual(toy.read(dest), content, str(dest))
        gene = research.extract(toy.read(source), "lead_trace")
        with patch.object(sys, "path", [str(source.parent), *sys.path]):
            from leaky_funnel_probe import lead_trace
        inputs = [[t % 23 != 22, (.95, .3, 1, .6)[t % 4]] for t in range(160)]
        state = 0
        for row, values in zip(run_js(gene, inputs), inputs, strict=True):
            state = float(lead_trace(state, *values))
            self.assertAlmostEqual(row[0], state, places=12)
        route, = research.probe(gene)
        self.assertEqual([route["idleValue"], route["pulseValue"]], [1, .9])
        self.assertAlmostEqual(route["delta"], 1 - .9**18, places=6)

    def test_holdout_and_control(self):
        for path in compiler.SHELF.glob("*.json"):
            rule = json.loads(toy.read(path))
            args = rule["symbol"], rule["arity"]
            train = compiler.examples(*args, False)
            held = compiler.examples(*args, True)
            self.assertFalse({x for x,_ in train}.intersection(x for x,_ in held))
            compiler.verify(rule, *args)
