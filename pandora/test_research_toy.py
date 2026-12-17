"""Independent checks for research -> browser adapter inference."""
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from mendel import research
from pandora import toy


def run_js(gene, inputs):
    runner = """
const results = [];
let state = config.initial;
for (const ports of config.inputs) {
  const values = advance(state, ports);
  results.push(values);
  state = config.feedback.map(index => values[index]);
}
console.log(JSON.stringify(results));
"""
    config = dict(initial=gene["initial"], feedback=gene["feedback"], inputs=inputs)
    code = research.adapter(gene) + "const config = " + json.dumps(config) + ";\n" + runner
    return json.loads(subprocess.check_output(["node", "-"], input=code, text=True, timeout=10))


class Research(unittest.TestCase):
    def compare(self, filename, ports, reference):
        path = toy.ROOT / filename
        with patch("pandora.hive.consult", side_effect=AssertionError):
            files = toy.generate(path)
        for dest, content in files.items():
            self.assertEqual(toy.read(dest), content, str(dest))
        gene = research.extract(toy.read(path))
        observed = run_js(gene, ports)
        expected = list(reference)
        self.assertEqual(len(observed), len(expected))
        worst = max(abs(a - float(b)) for row, target in zip(observed, expected)
                    for a, b in zip(row, target, strict=True))
        print(filename, len(observed), "ticks, worst error", worst)
        self.assertLess(worst, 1e-10)

    def test_shell(self):
        from sphero.rocking import advance
        ports = [[(i % 31) - 15, 1.6, .025 if i < 80 else .45] for i in range(160)]
        def reference():
            state = (0.,)*6
            for values in ports:
                state = advance(state, *values)
                yield state
        self.compare("sphero/rocking.py", ports, reference())

    def test_charge(self):
        from volumes import engine
        with patch.dict("sys.modules", {"engine":engine}):
            from volumes.capacitor_probe import step
        ports = [[(i % 9 - 3)/4, int(i % 5 == 0), 2, .75] for i in range(160)]
        def reference():
            state = Fraction()
            for values in ports:
                out = step(state, *map(Fraction, values))
                state = out[0]
                yield out
        self.compare("volumes/capacitor_probe.py", ports, reference())

    def test_unseen_class(self):
        text = """raise RuntimeError('must never import me')
class Reservoir:
    def __init__(self):
        self.depth = 2
    def tick(self, influx, factor=0.8):
        self.depth *= factor
        self.depth += influx
        return self.depth * 3
"""
        gene = research.extract(text)
        self.assertEqual(gene["initial"], [2])
        self.assertEqual(gene["defaults"], [1, .8])
        self.assertEqual(run_js(gene, [[1,.5],[0,.5]]), [[2,6],[1,3]])
        with tempfile.TemporaryDirectory(dir=toy.ROOT) as folder:
            Path(folder,"pool.py").write_text(text)
            with patch("pandora.hive.consult", return_value="0 pen"):
                products = toy.generate(folder, grow=True, live=True)
            self.assertEqual(len(products), 10)
            self.assertFalse(any(Path(folder).glob("*.json")))

    def test_mutation(self):
        text = "def flow(packet, kick):\n return packet[0]+kick, packet[1]+2*kick"
        gene = research.extract(text, "flow")
        self.assertEqual(run_js(gene, [[1],[0]]), [[1,2],[1,2]])
        research.configure(gene, dict(gene, feedback=[1,0], equations=["arbitrary code"]))
        self.assertEqual(run_js(gene, [[1],[0]]), [[1,2],[2,1]])
        with self.assertRaises(ValueError):
            research.configure(gene, dict(gene, feedback=[2,0]))

    def test_refuse(self):
        for text in ["def tick(a,b): return open('x')", "def step(a,b): return a + unknown(b)",
                     "def tick(a,b): return a\ndef step(a,b): return a"]:
            with self.assertRaises(ValueError):
                research.extract(text)
        with self.assertRaisesRegex(ValueError, "No tested pulse"):
            research.probe(research.extract("def advance(a,b): return a"))
