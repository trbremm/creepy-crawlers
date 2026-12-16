"""Lower typed robot genes into ordinary DrFrankenstein scalar modules."""
from dataclasses import dataclass
from typing import Callable

from . import artifacts, engine, genome
from .engine import keys, name, require, scalar
from .genome import node
from .relations import relation


def literal(x):
    return {"value": x}


ZERO = literal(0)
ONE = literal(1)


def clock(period):
    require(type(period) is int and period in (8, 12, 16), "Expected signed period 8, 12 or 16")
    gene = genome.gene(f"flash every {period} ticks")
    _, descriptor, _ = genome.variant(gene, "signed")
    return descriptor["modules"]["ring"]


def limits(low, high):
    require(scalar(low) < scalar(high), "Expected low < high in metres")
    # threshold(d, 0, 1) gives +1 for d >= 0 and -1 otherwise.
    # Subtracting one before nonzero keeps equality inside the interval.
    return {
        "negative": node("half", "@x"),
        "from_low": node("add", "@x", literal(str(-scalar(low)))),
        "from_high": node("add", "negative.out", literal(high)),
        "lo": node("threshold", "from_low.out", ZERO, ONE),
        "hi": node("threshold", "from_high.out", ZERO, ONE),
        "below": node("add", "lo.out", literal(-1)),
        "above": node("add", "hi.out", literal(-1)),
        "low": node("nonzero", "below.out"),
        "high": node("nonzero", "above.out"),
    }


def memory():
    return {"reverse": node("latch", genome.link("reverse", False), "@set", "@clear")}


def stroke():
    return {"sign": node("select", "@reverse", literal(-1), ONE),
            "drive": node("select", "@tick", "sign.out", ZERO)}


def inhibit():
    return {"drive": node("select", "@stop", ZERO, "@drive")}


def speed(mps):
    require(scalar(mps) > 0, "Expected positive speed scale")
    return {"speed": node("mul", "@drive", literal(mps))}


def differential(limit):
    require(type(limit) is int and 1 <= limit <= 255, "Expected motor limit in 1..255")
    nodes = {"negative": node("half", "@turn")}
    for side, turn in (("left", "negative.out"), ("right", "@turn")):
        nodes[side+"_sum"] = node("add", "@drive", turn)
        nodes[side+"_unit"] = node("clip", side+"_sum.out", ONE)
        nodes[side] = node("mul", side+"_unit.out", literal(limit))
    return nodes


@dataclass(frozen=True)
class Part:
    inputs: dict
    outputs: dict
    build: Callable


PARTS = {
    "relation": Part({"bit": "flag"}, {"answer": "flag"}, relation),
    "clock": Part({}, {"tick": "flag"}, clock),
    "limits": Part({"x": "m"}, {"low": "flag", "high": "flag"}, limits),
    "memory": Part({"set": "flag", "clear": "flag"}, {"reverse": "flag"}, memory),
    "stroke": Part({"tick": "flag", "reverse": "flag"}, {"drive": "unit"}, stroke),
    "inhibit": Part({"stop": "flag", "drive": "unit"}, {"drive": "unit"}, inhibit),
    "speed": Part({"drive": "unit"}, {"speed": "m/s"}, speed),
    "differential": Part({"drive": "unit", "turn": "unit"},
                         {"left": "motor", "right": "motor"}, differential),
}

BODIES = {
    "frankenbolt": {"inputs": {"x_m": "m", "park": "flag"}, "outputs": {"drive_mps": "m/s"},
                    "tick_ms": 200, "frame": "arena"},
    "bolt_direct": {"inputs": {"x_m": "m"}, "outputs": {"left": "motor", "right": "motor"},
                    "tick_ms": 100, "frame": "relative locator"},
}


def catalog():
    from inspect import signature
    from .robot_live import LIVE_BODY, LIVE_PARTS
    parts = {key: dict(inputs=p.inputs, outputs=p.outputs, parameters=list(signature(p.build).parameters))
             for key, p in PARTS.items()}
    return {"bodies": {**BODIES, "frankenbolt_live": LIVE_BODY}, "parts": {**parts, **LIVE_PARTS}}


def wire_type(unit):
    return "flag" if unit == "flag" else "scalar"


def compile_robot(dna):
    keys(dna, ("version", "body", "genes", "outputs", "cases"))
    require(type(dna["version"]) is int and dna["version"] == 1, "Expected robot genome v1")
    if dna["body"] == "frankenbolt_live":
        from .robot_live import compile_live
        return compile_live(dna)
    body = BODIES.get(dna["body"])
    require(body, "Unknown robot body")
    descriptor = scalar_board(dna, body)
    for case in dna["cases"]:
        require({c["port"] for c in case["checks"]} == body["outputs"].keys(),
                "Include a replay check for every actuator")
    artifact = artifacts.build(descriptor)
    payload = artifact["payload"]
    payload["robot"] = dict(body=dna["body"], genome_sha256=artifacts.digest(dna), **body)
    artifact["sha256"] = artifacts.digest(payload)
    artifacts.verify(artifact)
    return artifact


def scalar_board(dna, body):
    modules, nodes = {}, {}
    units = {"@"+k: v for k, v in body["inputs"].items()}
    require(isinstance(dna["genes"], list), "Expected a gene list")
    for gene in dna["genes"]:
        keys(gene, ("id", "part", "inputs"), ("params",))
        key = name(gene["id"])
        require(key not in modules and key != "robot" and not key.startswith("_ring_"),
                f"Reserved or duplicate gene {key}")
        part = PARTS.get(gene["part"])
        require(part, f"Unknown part for {key}")
        params = gene.get("params", {})
        try:
            inner = part.build(**params)
        except TypeError as error:
            raise ValueError(f"{key}: {error}") from error
        if part.build is clock:
            # Use only the certified module's public cut and flash ports.
            modules["_ring_"+key] = inner
            inner = {"ring": dict(use="_ring_"+key, inputs={"open": literal(False)}),
                     "tick": node("nonzero", "ring.flash")}
        modules[key] = dict(inputs={k: wire_type(u) for k, u in part.inputs.items()},
                            nodes=inner, outputs={k: dict(type=wire_type(u), source=k+".out")
                                                  for k, u in part.outputs.items()})
        units.update({key+"."+k: u for k, u in part.outputs.items()})

    def bind(source, unit):
        if (type(source) is bool and unit == "flag") or (
                type(source) is int and source == 0 and unit == "unit"):
            return literal(source)
        require(isinstance(source, str) and source in units, f"Unavailable source {source!r}")
        require(units[source] == unit, f"{source}: expected {unit}, got {units[source]}")
        return source

    for gene in dna["genes"]:
        key, inputs = gene["id"], gene["inputs"]
        ports = PARTS[gene["part"]].inputs
        keys(inputs, ports)
        nodes[key] = dict(use=key, inputs={k: bind(inputs[k], u) for k, u in ports.items()})
    keys(dna["outputs"], body["outputs"])
    modules["robot"] = dict(inputs={k: wire_type(u) for k, u in body["inputs"].items()},
                            nodes=nodes, outputs={
                                k: dict(type=wire_type(u), source=bind(dna["outputs"][k], u))
                                for k, u in body["outputs"].items()})
    return dict(version=1, entry="robot", modules=modules, cases=dna["cases"])
