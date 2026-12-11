"""Compile declarative circuits into a portable flat schedule."""

import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
from fractions import Fraction
from graphlib import TopologicalSorter
import json
from pathlib import Path
import re
from types import MappingProxyType
from typing import Mapping


SCALAR = "scalar"
FLAG = "flag"
TYPES = {SCALAR, FLAG}
OPS = {
    "add": ((SCALAR, SCALAR), SCALAR, lambda a, b: a + b),
    "mul": ((SCALAR, SCALAR), SCALAR, lambda a, b: a * b),
    "half": ((SCALAR,), SCALAR, lambda x: -x),
    "clip": ((SCALAR, SCALAR), SCALAR, lambda x, limit: max(-limit, min(limit, x))),
    "threshold": ((SCALAR, SCALAR, SCALAR), SCALAR,
                  lambda x, limit, power: power if x >= limit else -power if x <= -limit else 0),
    "select": ((FLAG, SCALAR, SCALAR), SCALAR, lambda flag, a, b: a if flag else b),
    "nonzero": ((SCALAR,), FLAG, bool),
    "latch": ((FLAG, FLAG, FLAG), FLAG, lambda previous, set_, reset: not reset and (set_ or previous)),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def name(value):
    require(isinstance(value, str) and re.fullmatch(r"[a-zA-Z_][a-zA-Z_0-9]*", value), f"Invalid name {value!r}")
    return value


def scalar(value):
    require(type(value) is int or (isinstance(value, str) and re.fullmatch(r"-?\d+(?:/\d+)?", value)),
            f"Expected an integer or rational string, got {value!r}")
    try:
        return Fraction(value)
    except ZeroDivisionError as exc:
        raise ValueError("A rational denominator must be positive") from exc


def value_as(value, type_):
    if type_ == SCALAR:
        return scalar(value)
    require(type(value) is bool, f"Expected a boolean, got {value!r}")
    return value


def keys(obj, required, optional=()):
    require(isinstance(obj, dict), f"Expected an object, got {obj!r}")
    extra, missing = obj.keys() - set(required) - set(optional), set(required) - obj.keys()
    require(not (extra or missing), f"Unexpected fields {sorted(extra)} or missing fields {sorted(missing)}")


def parameter(value, params):
    if isinstance(value, dict) and "param" in value:
        keys(value, ("param",))
        key = value["param"]
        require(key in params, f"Unknown parameter {key!r}")
        return params[key]
    return value


@dataclass(frozen=True)
class Link:
    source: str | None
    delay: int
    initial: Fraction | bool


@dataclass(frozen=True)
class CircuitGraph:
    inputs: Mapping[str, str]
    outputs: Mapping[str, str]
    types: Mapping[str, str]
    nodes: Mapping[str, tuple[str, tuple[Link, ...]]]


class Compiler:
    types_allowed = TYPES
    operations = OPS
    literal = staticmethod(value_as)

    def __init__(self, descriptor):
        keys(descriptor, ("version", "entry", "modules", "cases"), ("description",))
        require(type(descriptor["version"]) is int and descriptor["version"] == 1, "Expected descriptor version 1")
        self.modules = descriptor["modules"]
        self.entry = descriptor["entry"]

    def add(self, path, type_):
        require(type_ in self.types_allowed, f"{path}: unknown port type {type_!r}")
        require(path not in self.types, f"Duplicate port {path}")
        self.types[path] = type_
        return path

    def link(self, raw, expected, scope, params):
        if not isinstance(raw, dict):
            raw = {"from": raw}
        if "value" in raw:
            keys(raw, ("value",))
            return Link(None, 0, self.literal(parameter(raw["value"], params), expected))
        keys(raw, ("from",), ("delay", "initial"))
        origin = raw["from"]
        require(origin in scope, f"Unknown socket {origin!r}")
        source = scope[origin]
        require(self.types[source] == expected, f"{origin}: expected {expected}, found {self.types[source]}")
        delay = parameter(raw.get("delay", 0), params)
        require(type(delay) is int and delay >= 0, f"{origin}: invalid delay")
        require(delay or "initial" not in raw, f"{origin}: initial value requires a delayed link")
        default = False if expected == FLAG else 0
        return Link(source, delay, self.literal(parameter(raw.get("initial", default), params), expected))

    def declare(self, module, prefix):
        require(module in self.modules, f"Unknown module {module!r}")
        spec = self.modules[module]
        keys(spec, ("inputs", "nodes", "outputs"), ("parameters", "description"))
        ports = {k: self.add(prefix + "/@" + name(k), t) for k, t in spec["inputs"].items()}
        outputs = {}
        for k, out in spec["outputs"].items():
            keys(out, ("type", "source"))
            outputs[k] = self.add(prefix + "/!" + name(k), out["type"])
        return ports, outputs

    def expand(self, module, prefix, ports, outputs, overrides, chain):
        require(module not in chain, f"Recursive module nesting {' -> '.join((*chain, module))}")
        spec = self.modules[module]
        defaults = spec.get("parameters", {})
        require(overrides.keys() <= defaults.keys(), f"{prefix}: unknown parameter override")
        params = dict(defaults, **overrides)
        scope = {"@" + k: v for k, v in ports.items()}
        children = {}
        for k, node in spec["nodes"].items():
            location = prefix + "/" + name(k)
            if "use" in node:
                keys(node, ("use", "inputs"), ("parameters",))
                ins, outs = self.declare(node["use"], location)
                scope.update({f"{k}.{out}": path for out, path in outs.items()})
                children[k] = (location, ins, outs)
            else:
                keys(node, ("op", "inputs"))
                op = node["op"]
                require(op in self.operations, f"{location}: unknown operation {op!r}")
                scope[f"{k}.out"] = self.add(location, self.operations[op][1])

        for k, node in spec["nodes"].items():
            if k in children:
                location, ins, outs = children[k]
                require(node["inputs"].keys() == ins.keys(), f"{location}: module input names do not match")
                for port, binding in node["inputs"].items():
                    target = ins[port]
                    self.nodes[target] = ("copy", [self.link(binding, self.types[target], scope, params)])
                settings = {k: parameter(v, params) for k, v in node.get("parameters", {}).items()}
                self.expand(node["use"], location, ins, outs, settings, (*chain, module))
            else:
                op = node["op"]
                args = node["inputs"]
                signature = self.operations[op][0]
                require(isinstance(args, list) and len(args) == len(signature), f"{k}: wrong number of operands")
                self.nodes[scope[f"{k}.out"]] = (op, [self.link(a, t, scope, params)
                                                       for a, t in zip(args, signature, strict=True)])
        for k, out in spec["outputs"].items():
            self.nodes[outputs[k]] = ("copy", [self.link(out["source"], out["type"], scope, params)])

    def elaborate(self, overrides=None):
        """Expand modules and type-check links while retaining named ports."""
        self.types = {}
        self.nodes = {}
        ins, outs = self.declare(self.entry, "root")
        self.expand(self.entry, "root", ins, outs, overrides or {}, ())
        nodes = {dest: (op, tuple(operands)) for dest, (op, operands) in self.nodes.items()}
        return CircuitGraph(MappingProxyType(ins), MappingProxyType(outs),
                            MappingProxyType(self.types.copy()), MappingProxyType(nodes))

    def build(self, overrides=None, *, prune_dead=False):
        return schedule(self.elaborate(overrides), prune_dead=prune_dead)


def live_ports(graph):
    """Keep the input interface and every dependency of an observable output."""
    live = set(graph.inputs.values())
    pending = list(graph.outputs.values())
    while pending:
        dest = pending.pop()
        if dest in live:
            continue
        live.add(dest)
        if dest in graph.nodes:
            _, operands = graph.nodes[dest]
            # A delayed read still makes its producer live on earlier ticks.
            pending.extend(link.source for link in operands if link.source is not None)
    return live


def schedule(graph, *, prune_dead=False):
    """Lower the typed graph to the existing version-1 execution schedule."""
    dependencies = {node: [link.source for link in args if link.source is not None and not link.delay]
                    for node, (_, args) in graph.nodes.items()}
    # Validate the entire graph, including any branch that may be pruned.
    order = list(TopologicalSorter(dependencies).static_order())
    live = live_ports(graph) if prune_dead else graph.types
    aliases = {}
    steps = []
    scheduled = [dest for dest in order if dest in live and dest in graph.nodes]
    for dest in scheduled:
        op, operands = graph.nodes[dest]
        if op == "copy" and operands[0].source is not None and not operands[0].delay:
            source = operands[0].source
            aliases[dest] = aliases.get(source, source)
    slots = {key: i for i, key in enumerate(k for k in graph.types if k in live and k not in aliases)}

    def slot(key):
        return slots[aliases.get(key, key)]

    for dest in scheduled:
        if dest in aliases:
            continue
        op, operands = graph.nodes[dest]
        steps.append([slot(dest), op, [[slot(link.source) if link.source is not None else -1,
                                        link.delay, encoded(link.initial)] for link in operands]])
    delay = max((link[1] for _, _, args in steps for link in args), default=0)
    return dict(version=1, names=list(slots), depth=delay + 1,
                inputs={k: [slots[v], graph.types[v]] for k, v in graph.inputs.items()},
                outputs={k: [slot(v), graph.types[v]] for k, v in graph.outputs.items()}, steps=steps)


def encoded(value):
    return value if type(value) is bool else str(value)


def decode(value):
    return value if type(value) is bool else Fraction(value)


def inputs_for(program, case):
    keys(case, ("name", "ticks", "inputs"), ("parameters", "checks"))
    ticks = case["ticks"]
    require(type(ticks) is int and ticks > 0, "Case ticks must be positive")
    require(case["inputs"].keys() == program["inputs"].keys(), "Case must supply every entry input")
    timeline = [[] for _ in range(ticks)]
    for key, spec in case["inputs"].items():
        keys(spec, ("default",), ("at", "spans"))
        slot, type_ = program["inputs"][key]
        default = value_as(spec["default"], type_)
        at = spec.get("at", {})
        require(all(re.fullmatch(r"0|[1-9][0-9]*", t) and int(t) < ticks for t in at),
                f"{key}: event tick out of range or malformed")
        changes = {int(k): value_as(v, type_) for k, v in at.items()}
        for span in spec.get("spans", []):
            keys(span, ("start", "stop", "value"))
            start, stop = span["start"], span["stop"]
            require(type(start) is int and type(stop) is int and 0 <= start < stop <= ticks,
                    f"{key}: invalid input span")
            require(not any(t in changes for t in range(start, stop)), f"{key}: input events overlap")
            changes.update(dict.fromkeys(range(start, stop), value_as(span["value"], type_)))
        for i in range(ticks):
            timeline[i].append([slot, encoded(changes.get(i, default))])
    return timeline


def prepare(program, timeline):
    steps = [(dest, OPS[op][2] if op != "copy" else lambda x: x,
              [(slot, delay, decode(initial)) for slot, delay, initial in args])
             for dest, op, args in program["steps"]]
    inputs = [[(slot, decode(value)) for slot, value in row] for row in timeline]
    outputs = [record[0] for record in program["outputs"].values()]
    return len(program["names"]), program["depth"], steps, inputs, outputs


class Runner:
    """Bounded-delay state for streaming observations through a prepared graph."""

    def __init__(self, width, depth, steps, outputs):
        self.depth = depth
        self.steps = steps
        self.outputs = outputs
        self.states = [[None] * width for _ in range(depth)]
        self.tick = 0

    @classmethod
    def from_program(cls, program):
        width, depth, steps, _, outputs = prepare(program, [])
        return cls(width, depth, steps, outputs)

    def step(self, external, *, encode_output=True):
        tick, depth = self.tick, self.depth
        current = self.states[tick % depth]
        for slot, value in external:
            current[slot] = value
        for dest, fn, args in self.steps:
            current[dest] = fn(*(initial if slot < 0 or tick < delay
                                 else self.states[(tick - delay) % depth][slot]
                                 for slot, delay, initial in args))
        self.tick += 1
        if encode_output:
            return [encoded(current[slot]) for slot in self.outputs]
        return [current[slot] for slot in self.outputs]


def run_prepared(prepared):
    width, depth, steps, inputs, outputs = prepared
    runner = Runner(width, depth, steps, outputs)
    return [runner.step(external) for external in inputs]


def run(program, timeline):
    return run_prepared(prepare(program, timeline))


def check_trace(program, trace, checks):
    outputs = {key: (i, t) for i, (key, (_, t)) in enumerate(program["outputs"].items())}
    for check in checks:
        keys(check, ("tick", "port", "equals"))
        tick, key = check["tick"], check["port"]
        require(type(tick) is int and 0 <= tick < len(trace) and key in outputs,
                f"Invalid trace check {check!r}")
        port, type_ = outputs[key]
        observed = trace[tick][port]
        require(observed == encoded(value_as(check["equals"], type_)),
                f"tick {tick}, port {key}: expected {check['equals']!r}, observed {observed!r}")


def compile_cases(descriptor, *, prune_dead=False):
    names = set()
    for case in descriptor["cases"]:
        key = name(case["name"])
        require(key not in names, f"Duplicate case {key}")
        names.add(key)
        try:
            program = Compiler(descriptor).build(case.get("parameters"), prune_dead=prune_dead)
            timeline = inputs_for(program, case)
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            raise ValueError(f"{key}: {exc}") from exc
        yield dict(name=key, program=program, timeline=timeline, checks=case.get("checks", []))
    require(names, "A descriptor needs at least one case")


def replay_case(case):
    try:
        trace = run(case["program"], case["timeline"])
        check_trace(case["program"], trace, case["checks"])
    except (ValueError, KeyError, TypeError, IndexError, AttributeError, ZeroDivisionError) as exc:
        raise ValueError(f"case {case['name']}: {exc}") from exc
    return trace


def execute(descriptor, *, prune_dead=False):
    runs = []
    for case in compile_cases(descriptor, prune_dead=prune_dead):
        trace = replay_case(case)
        runs.append(dict(name=case["name"], program=case["program"],
                         timeline=case["timeline"], trace=trace, checks=case["checks"]))
    return dict(version=1, runs=runs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("descriptor", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--emit-js", type=Path, help="Optional specialized Number backend (.mjs)")
    parser.add_argument("--prune-dead", action="store_true", help="Drop operations that cannot reach an output")
    args = parser.parse_args()
    try:
        result = execute(json.loads(args.descriptor.read_text(encoding="utf-8")), prune_dead=args.prune_dead)
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        parser.error(str(exc))
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    destination = args.out or Path(__file__).with_name("results") / f"{args.descriptor.stem}_compiled_{stamp}.json"
    with destination.open("x", encoding="utf-8") as file:
        json.dump(result, file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    if args.emit_js:
        from emit_js import emit
        with args.emit_js.open("x", encoding="utf-8") as file:
            file.write(emit(result))
    print(f"{len(result['runs'])} cases passed. Wrote {destination}")


if __name__ == "__main__":
    main()
