"""Compile a numeric step from Python syntax. Never import or execute the research module."""
import ast
import json
import math
from pathlib import Path
import subprocess

from .toy import digest
from .compiler import Compiler

VERSION = "research-step-v1"
HERE = Path(__file__).parent
NAMES = ("advance", "step", "tick", "update", "evolve", "transition")
OPS = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/", ast.Pow: "**"}
CMP = {ast.Lt: "<", ast.Gt: ">", ast.LtE: "<=", ast.GtE: ">=", ast.Eq: "===", ast.NotEq: "!=="}
ARITY = {**dict.fromkeys("abs sin cos tan exp expm1 log tanh sqrt sign".split(), 1),
         "min": 2, "max": 2, "clip": 3, "Fraction": 2}


def fail(node):
    raise ValueError(f"Unsupported numeric operation at line {node.lineno}: {type(node).__name__}")


def items(node):
    return node.elts if isinstance(node, (ast.List, ast.Tuple)) else [node]


def lower(node, env):
    """Only numeric literals, compiler-owned slots, arithmetic and allowlisted functions."""
    def emit(n):
        return lower(n, env)

    if isinstance(node, ast.Constant) and type(node.value) in (float, int, bool):
        if abs(node.value) <= 2**53:
            return "(" + json.dumps(node.value) + ")"
    if isinstance(node, ast.Name) and node.id in env:
        return env[node.id]
    if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name) and isinstance(node.slice, ast.Constant):
        key = (node.value.id, node.slice.value)
        if key in env:
            return env[key]
    if isinstance(node, ast.Attribute) and ast.unparse(node) in ("np.pi", "math.pi"):
        return "Math.PI"
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mod) and Compiler in env:
        return env[Compiler].lower("operator.mod", [emit(node.left), emit(node.right)])
    if isinstance(node, ast.BinOp) and type(node.op) in OPS:
        return f"({emit(node.left)} {OPS[type(node.op)]} {emit(node.right)})"
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        return "(" + ("-" if isinstance(node.op, ast.USub) else "+") + emit(node.operand) + ")"
    if isinstance(node, ast.Compare) and all(type(op) in CMP for op in node.ops):
        terms = [emit(n) for n in [node.left, *node.comparators]]
        return "(" + " && ".join(f"{terms[i]} {CMP[type(op)]} {terms[i+1]}"
                                 for i, op in enumerate(node.ops)) + ")"
    if isinstance(node, ast.IfExp):
        return f"({emit(node.test)} ? {emit(node.body)} : {emit(node.orelse)})"
    if isinstance(node, ast.Call) and not node.keywords:
        name = ast.unparse(node.func)
        if name.startswith(("np.", "math.")):
            name = name.split(".", 1)[1]
        name = {"minimum": "min", "maximum": "max"}.get(name, name)
        if ARITY.get(name) == len(node.args):
            args = [emit(a) for a in node.args]
            if name == "clip":
                return f"Math.min({args[2]}, Math.max({args[1]}, {args[0]}))"
            if name == "Fraction":
                return f"({args[0]} / {args[1]})"
            return "Math." + name + "(" + ", ".join(args) + ")"
        if Compiler in env:
            return env[Compiler].lower(ast.unparse(node.func), [emit(a) for a in node.args])
    fail(node)


def constants(tree, fn, compiler):
    # Only pull in module constants reachable from this transition. A different
    # experiment in the same file must not trigger a hive request or shelf edit.
    needed = {node.id for node in ast.walk(fn) if isinstance(node, ast.Name)
              and isinstance(node.ctx, ast.Load) and node.id.isupper()}
    needed.difference_update(arg.arg for arg in fn.args.posonlyargs + fn.args.args)
    definitions = []
    for stmt in reversed(tree.body):
        if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1:
            targets, values = items(stmt.targets[0]), items(stmt.value)
            wanted = [(dest.id, value) for dest, value in zip(targets, values)
                      if isinstance(dest, ast.Name) and dest.id in needed]
            if wanted and len(targets) != len(values):
                fail(stmt)
            needed.difference_update(name for name, _ in wanted)
            for name, value in wanted:
                definitions.append((name, value))
                needed.update(n.id for n in ast.walk(value) if isinstance(n, ast.Name) and n.id.isupper())
    env = {Compiler: compiler}
    for name, value in reversed(definitions):
        env[name] = lower(value, env)
    return env


def equations(body, env, outputs):
    lines = []
    for stmt in body:
        if isinstance(stmt, ast.Assert):
            test = stmt.test
            if isinstance(test, ast.Compare) and len(test.ops) == 1 and isinstance(test.ops[0], ast.Eq):
                check = f"Math.abs({lower(test.left, env)} - {lower(test.comparators[0], env)}) <= 1e-9"
            else:
                check = lower(test, env)
            lines.append(f'if (!({check})) throw Error("Source assertion failed on line {stmt.lineno}");')
            continue
        if isinstance(stmt, ast.AugAssign) and isinstance(stmt.target, ast.Name):
            targets = [stmt.target]
            values = [ast.copy_location(ast.BinOp(stmt.target, stmt.op, stmt.value), stmt)]
        elif isinstance(stmt, ast.Assign) and len(stmt.targets) == 1:
            targets, values = items(stmt.targets[0]), items(stmt.value)
        else:
            fail(stmt)
        if len(targets) != len(values) or not all(isinstance(t, ast.Name) for t in targets):
            fail(stmt)
        # Bind simultaneous assignments only after all right sides have been lowered.
        for t, value in zip(targets, [lower(v, env) for v in values]):
            slot = f"v{len(lines)}"
            lines.append(f"const {slot} = {value};")
            env[t.id] = slot
    lines.append("return [" + ", ".join(lower(out, env) for out in outputs) + "];")
    return lines


def candidates(tree, entry=None):
    for node in tree.body:
        owner = node if isinstance(node, ast.ClassDef) else None
        for fn in owner.body if owner else [node]:
            if isinstance(fn, ast.FunctionDef):
                full = owner.name + "." + fn.name if owner else fn.name
                if (full == entry if entry else fn.name in NAMES):
                    yield full, owner, fn


def object_step(tree, cls, fn, compiler):
    """Project literal fields to a packed state without constructing an object."""
    init = next((f for f in cls.body if isinstance(f, ast.FunctionDef) and f.name == "__init__"), None)
    if (not init or cls.bases or cls.decorator_list or init.decorator_list or fn.decorator_list
            or len(init.args.args) != 1 or not fn.args.args or fn.args.args[0].arg != "self"
            or fn.args.vararg or fn.args.kwarg or fn.args.kwonlyargs or fn.args.posonlyargs):
        raise ValueError("Expected plain scalar fields initialized by __init__(self)")
    fields = {}
    for stmt in init.body:
        if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):
            continue
        if not isinstance(stmt, ast.Assign) or len(stmt.targets) != 1:
            fail(stmt)
        left, right = items(stmt.targets[0]), items(stmt.value)
        if len(left) != len(right):
            fail(stmt)
        for key, value in zip(left, right):
            if not isinstance(key, ast.Attribute) or ast.unparse(key.value) != "self":
                fail(key)
            number = ast.literal_eval(value)
            if type(number) not in (int, float) or not abs(number) < 1e12:
                fail(value)
            fields[key.attr] = number
    if not fields or len(fields) > 32:
        raise ValueError("Expected 1 to 32 numeric state fields")

    class Slots(ast.NodeTransformer):
        def visit_Attribute(self, node):
            if ast.unparse(node.value) == "self":
                if node.attr not in fields:
                    fail(node)
                return ast.copy_location(ast.Name("self." + node.attr, node.ctx), node)
            return self.generic_visit(node)

    body = Slots().visit(fn).body
    if ast.get_docstring(fn) is not None:
        body = body[1:]
    extra = []
    if body and isinstance(body[-1], ast.Return):
        result = body.pop().value
        if result is not None:
            extra = items(result)
    inputs = [a.arg for a in fn.args.args[1:]]
    if not 1 <= len(inputs) <= 12:
        raise ValueError("Expected one to twelve numeric inputs")
    env = constants(tree, fn, compiler)
    env.update({"self."+k: f"s[{i}]" for i,k in enumerate(fields)})
    env.update({k: f"u[{i}]" for i,k in enumerate(inputs)})
    outputs = [ast.Name("self."+k, ast.Load()) for k in fields] + extra
    return dict(state=list(fields), inputs=inputs, outputs=list(fields) +
                [f"reading {i+1}" for i in range(len(extra))], initial=list(fields.values()),
                feedback=list(range(len(fields))), defaults=default_values(inputs, fn.args),
                equations=equations(body, env, outputs))


def extract(text, entry=None, *, compiler=None):
    compiler = compiler or Compiler()
    gene = _extract(text, entry, compiler)
    if compiler.used:
        gene["compiler"] = dict(compiler.used)
    return gene


def _extract(text, entry, compiler):
    try:
        tree = ast.parse(text)
    except SyntaxError as exc:
        raise ValueError(f"Invalid source at line {exc.lineno}") from exc
    found = list(candidates(tree, entry))
    if len(found) != 1:
        raise ValueError("Choose one Python transition with --entry. Found " + str([f[0] for f in found]))
    name, owner, fn = found[0]
    info = dict(version=VERSION, digest=digest(text), function=name, line=fn.lineno)
    if owner:
        return dict(info, **object_step(tree, owner, fn, compiler))
    args = fn.args
    names = [a.arg for a in args.posonlyargs + args.args]
    if (fn.decorator_list or args.vararg or args.kwarg or args.kwonlyargs or len(names) < 2
            or not isinstance(fn.body[-1], ast.Return) or fn.body[-1].value is None):
        raise ValueError(f"{fn.name} needs explicit state, inputs and one final return")
    body = fn.body[1:-1] if ast.get_docstring(fn) is not None else fn.body[:-1]
    outputs = items(fn.body[-1].value)
    state, inputs = names[:1], names[1:]
    env = constants(tree, fn, compiler)
    if (body and isinstance(body[0], ast.Assign) and isinstance(body[0].value, ast.Name)
            and body[0].value.id == names[0] and isinstance(body[0].targets[0], (ast.Tuple, ast.List))):
        state = [n.id if isinstance(n, ast.Name) else fail(n) for n in items(body[0].targets[0])]
        body = body[1:]
        if len(outputs) != len(state):
            raise ValueError("Packed state must return one value per component")
    elif any(isinstance(n, ast.Subscript) and isinstance(n.value, ast.Name) and n.value.id == names[0]
             for n in ast.walk(fn)):
        state = [f"{names[0]}[{i}]" for i in range(len(outputs))]
        env.update({(names[0], i): f"s[{i}]" for i in range(len(state))})
    elif 1 < len(outputs) < len(names) and all(
            isinstance(out, ast.Name) and out.id == names[i] for i, out in enumerate(outputs)):
        state, inputs = names[:len(outputs)], names[len(outputs):]
    if (not state or not outputs or len(set(state + inputs)) != len(state + inputs)
            or len(inputs) > 12 or len(outputs) > 32):
        raise ValueError("Ambiguous state or unsupported number of ports")
    env.update({k: f"s[{i}]" for i, k in enumerate(state)})
    env.update({k: f"u[{i}]" for i, k in enumerate(inputs)})
    readings = [out.id if isinstance(out, ast.Name) else state[i] if i < len(state)
                else f"output {i+1}" for i, out in enumerate(outputs)]
    return dict(info, state=state, inputs=inputs, outputs=readings, initial=[0]*len(state),
                feedback=list(range(len(state))), defaults=default_values(inputs, args),
                equations=equations(body, env, outputs))


def default_values(inputs, args):
    defaults = [1] * len(inputs)
    for i, value in enumerate(reversed(args.defaults)):
        if i >= len(inputs):
            break
        default = ast.literal_eval(value)
        if type(default) not in (int, float, bool) or not math.isfinite(default):
            fail(value)
        defaults[-i-1] = float(default)
    return defaults


def configure(gene, saved):
    """Reuse only declarative parameters. Executable text always comes from fresh lowering."""
    if saved.get("digest") != gene["digest"] or saved.get("function") != gene["function"]:
        raise ValueError("Research changed. Inspect the change and repeat --grow --live")
    for key in ("initial", "defaults", "feedback"):
        values = saved.get(key)
        if (not isinstance(values, list) or len(values) != len(gene[key]) or
                any(type(v) not in (int, float) or not abs(v) < 1e12 for v in values)):
            raise ValueError(f"Invalid research genome {key}")
        if key == "feedback" and any(type(v) is not int or not 0 <= v < len(gene["outputs"]) for v in values):
            raise ValueError("Feedback must point to an existing output")
        gene[key] = values
    return gene


def adapter(gene):
    return "function advance(s, u) {\n  " + "\n  ".join(gene["equations"]) + "\n}\n"


def probe(gene):
    code = adapter(gene) + (HERE / "probe_step.js").read_text(encoding="utf8")
    config = json.dumps({k: gene[k] for k in ("feedback", "initial", "defaults")})
    proc = subprocess.run(["node", "-"], input=code + f"\nprobe({config});", capture_output=True,
                          text=True, timeout=10)
    if proc.returncode:
        raise ValueError("Generated transition failed its Node probe: " + proc.stderr[:240])
    paths = json.loads(proc.stdout)
    if not paths:
        raise ValueError("No tested pulse changed both the next state and a later reading. Check state and defaults")
    return paths


def select(gene, paths, description, ask):
    routes = {str(i): [gene["inputs"][p["input"]], gene["outputs"][p["output"]]]
              for i, p in enumerate(paths[:24])}
    prompt = dict(study=description, function=gene["function"], state=gene["state"],
                  tested_input_output_pairs=routes)
    rule = 'root ::= (' + ' | '.join(json.dumps(i) for i in routes) + ') " " ("pen" | "facets")'
    reply = ask("Choose one tested pair for a playable experiment. Prefer an external drive over a "
                "material parameter, and a visible state over a diagnostic. Reply with the pair number "
                "and drawing style pen or facets.", json.dumps(prompt, ensure_ascii=False),
                14, grammar=rule).strip()
    if reply not in {f"{i} {style}" for i in routes for style in ("pen", "facets")}:
        raise ValueError("Hive choice outside tested research routes")
    index, style = reply.split()
    path = paths[int(index)]
    return dict(input=path["input"], output=path["output"], style=style)


def express(gene, paths, toy, filename):
    port, channel = toy["input"], toy["output"]
    if (toy["version"] != "live-research-v1" or toy["style"] not in ("pen", "facets")
            or type(port) is not int or type(channel) is not int
            or not any(p["input"] == port and p["output"] == channel for p in paths)):
        raise ValueError("Select a proven input/output pair from the research genome")
    drive, readout = gene["inputs"][port], gene["outputs"][channel]
    name = Path(filename).stem.replace("_", " ").replace("-", " ").capitalize()
    defaults = ", ".join(f"{key} = {v:g}" for i, (key, v) in enumerate(zip(gene["inputs"], gene["defaults"])) if i != port)
    wiring = ", ".join(f"{gene['outputs'][i]} → {key}" for key,i in zip(gene["state"], gene["feedback"]))
    method = (f"Each tick runs {gene['function']} from {Path(filename).name}. "
              f"Feedback after each tick is {wiring}. Initial state {gene['initial']}. "
              "The upper curve shows the selected reading. The lower strip marks the input, 1 during a pulse and 0 otherwise. The vertical scale follows the recent range.")
    if "idleValue" in paths[0]:
        method = method.replace("1 during a pulse and 0 otherwise", "a 10% dip from the usual value during a pulse")
    if defaults:
        method += " The other inputs stay fixed at " + defaults + "."
    title = name[:48] + " · What follows a pulse?"
    gesture = f"Tap to pulse the {drive} input. Watch the curve for {readout} after the pulse ends."
    spec = dict(slug=toy["slug"], date=toy["date"], kind="toy", level="method",
                title=title, card="volume-tide", source=filename,
                blurb=gesture, journal=gesture, method=method,
                limit="A live translation of one numeric step. The initial state, pulse and display scale are supplied by the toy. "
                      "The original experiment may use different inputs or units.",
                controls=[dict(id="length", label="Pulse length", min=1, initial=18, max=36)])
    spec["try"] = "Try two short pulses close together. Restart and try one long pulse. How long does the change last?"
    data = dict(initial=gene["initial"], feedback=gene["feedback"], inputs=gene["inputs"], outputs=gene["outputs"],
                defaults=gene["defaults"], routes=paths, genome=toy)
    renderer = "// Generated numeric transition and shared DaVinci player.\n(() => {\n'use strict';\n"
    renderer += adapter(gene) + (HERE / "research_player.js").read_text(encoding="utf8") + "\n})();\n"
    return spec, renderer, data
