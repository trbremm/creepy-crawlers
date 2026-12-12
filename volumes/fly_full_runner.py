"""Full two-axis lowering from 0105355b:fly/compile_field_probe.py."""

from fractions import Fraction
import json
import math

from .engine import Compiler, OPS, SCALAR
from .emit_js import emit


def descriptor(weights, alpha):
    nodes = {}
    def constant(value):
        return {"value": str(Fraction(value))}
    def op(name, *args, dest=None):
        dest = dest or f"n{len(nodes)}"
        nodes[dest] = {"op": name, "inputs": list(args)}
        return dest + ".out"
    def prev(k):
        return {"from": f"h{k}.out", "delay": 1}
    def sum_terms(terms):
        result = constant(0)
        for term in terms:
            result = op("add", result, term)
        return result

    incoming = [[] for _ in range(weights["n"])]
    sparse = weights["W"]
    for i, j, w in zip(sparse["i"], sparse["j"], sparse["w"], strict=True):
        incoming[i].append((j, w))
    inputs = ("ax", "ay", "bx", "by")
    for k in range(weights["n"]):
        if weights["isf"][k]:
            terms = [op("mul", "@" + port, constant(w)) for port, w in
                     zip(inputs, weights["fa"][k] + weights["fb"][k], strict=True)]
            value = terms[0]
            for term in terms[1:]:
                value = op("add", value, term)
        else:
            recurrent = sum_terms(op("mul", constant(w), prev(j)) for j, w in incoming[k])
            self_term = op("mul", constant(weights["A"][k]), prev(k))
            drive = op("add", op("add", self_term, recurrent), constant(weights["base"][k]))
            value = op("add", op("mul", constant(1 - alpha), prev(k)),
                       op("mul", constant(alpha), op("tanh", drive)))
        op("add", value, constant(0), dest=f"h{k}")

    arrows = [sum_terms(op("mul", f"h{k}.out", constant(weights["rd"][k][axis]))
                        for k in range(weights["n"]) if weights["sl"][k] == 1) for axis in (0, 1)]
    outputs = {axis: {"type": "scalar", "source": source}
               for axis, source in zip(("x", "y"), arrows, strict=True)}
    module = {"inputs": dict.fromkeys(inputs, "scalar"), "outputs": outputs, "nodes": nodes}
    return {"version": 1, "entry": "field", "modules": {"field": module}, "cases": []}


def streaming(program):
    # Keep the existing JS lowering, but expose a stateful single-tick runner.
    text = emit({"runs": [{"program": program}]})
    text = text[:text.index("export const runners")]
    text = text.replace("export function run0(inputs) {", "export function make() {")
    text = text.replace("  const trace = [];\n  for (let tick = 0; tick < inputs.length; tick++) {",
                        "  let tick = 0;\n  return function step(input) {")
    text = text.replace("of inputs[tick]", "of input")
    text = text.replace("    trace.push([", "    tick++;\n    return [")
    text = text.replace("]);\n  }\n  return trace;", "];\n  };")
    assert "trace" not in text and "tick++;" in text
    inputs = [program["inputs"][port][0] for port in ("ax", "ay", "bx", "by")]
    return text + f"export const inputs = {json.dumps(inputs)};\n"


class FullAdderCompiler(Compiler):
    operations = dict(OPS, tanh=((SCALAR,), SCALAR, math.tanh))


def full_runner_source(part):
    compiler = FullAdderCompiler(descriptor(part["weights"], part["alpha"]))
    return streaming(compiler.build(prune_dead=True))
