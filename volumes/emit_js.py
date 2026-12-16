"""Generate straight-line JavaScript from a validated portable volume schedule."""

import json


EXPRESSIONS = {
    "copy": "{0}",
    "tanh": "Math.tanh({0})",
    "add": "({0} + {1})",
    "mul": "({0} * {1})",
    "half": "(-{0})",
    "clip": "Math.max(-{1}, Math.min({1}, {0}))",
    "threshold": "({0} >= {1} ? {2} : {0} <= -{1} ? -{2} : 0)",
    "select": "({0} ? {1} : {2})",
    "nonzero": "({0} !== 0)",
    "latch": "(!{2} && ({1} || {0}))",
}


def function_source(program, index):
    constants = {}

    def constant(value):
        if type(value) is bool:
            return str(value).lower()
        if value not in constants:
            constants[value] = f"k{len(constants)}"
        return constants[value]

    def read(arg):
        slot, delay, initial = arg
        if slot < 0:
            return constant(initial)
        if not delay:
            return f"s[{slot}]"
        return f"(tick < {delay} ? {constant(initial)} : past{delay}[{slot}])"

    assignments = []
    past = set()
    for dest, op, args in program["steps"]:
        past.update(delay for slot, delay, _ in args if slot >= 0 and delay > 0)
        assignments.append(f"    s[{dest}] = " + EXPRESSIONS[op].format(*map(read, args)) + ";")
    depth = program["depth"]
    outputs = ", ".join(f"s[{slot}]" for slot, _ in program["outputs"].values())
    return "\n".join([
        f"export function run{index}(inputs) {{",
        *(f"  const {var} = parseRational({json.dumps(value)});" for value, var in constants.items()),
        f"  const states = Array.from({{length:{depth}}}, () => new Array({len(program['names'])}));",
        "  const trace = [];",
        "  for (let tick = 0; tick < inputs.length; tick++) {",
        f"    const s = states[tick % {depth}];",
        *(f"    const past{d} = states[(tick + {depth - d}) % {depth}];" for d in sorted(past)),
        "    for (const [slot, value] of inputs[tick]) s[slot] = value;",
        *assignments,
        f"    trace.push([{outputs}]);",
        "  }",
        "  return trace;",
        "}",
    ])


def emit(result):
    indices = range(len(result["runs"]))
    head = """// Generated from a validated volume descriptor. Inputs are prepared Numbers/booleans.
function parseRational(value) {
  const [numerator, denominator = '1'] = value.split('/');
  const a = Number(numerator), b = Number(denominator);
  if (!Number.isFinite(a) || !Number.isFinite(b) || b === 0)
    throw new Error('Rational outside JavaScript Number range');
  return a / b;
}
"""
    funcs = [function_source(result["runs"][i]["program"], i) for i in indices]
    return head + "\n".join(funcs) + "\nexport const runners = [" + ", ".join(f"run{i}" for i in indices) + "];\n"
