"""Observe a registered operation without recursively launching its suppliers."""
import json
import re

from .reflection import reflect, summary
from contextvars import ContextVar
from .registry import registry

observer = ContextVar("pandora_freud",default=None)


def levels(entries, operation=None, bits=None, *, screen=False):
    index = registry(entries)
    if not operation:
        return {"operations": index.names, "parts": sorted(k for k, v in index.parts.items() if v),
                "self": ["pandora." + name for name in sorted(index.commands)]}
    result = index.record(operation)
    if bits is not None:
        if result["operation"] != "check" or not re.fullmatch("[01]{3}", bits):
            raise ValueError("Only check takes three bits: claim, trace, noise.")
        if not result["replay"]:
            raise ValueError("Missing binary Reviewer or recorded inputs in this checkout.")
        result["case"] = compare(bits, reference=not screen)
        if result["volume"]:
            result["volume_actions"] = volume_actions(index, result)
    if not screen:
        result["mirror"] = reflect(result)
    return result


def volume_actions(index, result):
    """Run the same three pairs through a separately compiled comparator."""
    from volumes import engine
    descriptor = json.loads(index.read(result["volume"]))
    program = engine.Compiler(descriptor).build()
    runner = engine.Runner.from_program(program)
    actions = {}
    for key in ("reference", "placed", "shared"):
        if key not in result["case"]:
            continue
        reads = result["case"][key]["read"]
        pins = [(program["inputs"][name][0], engine.value_as(value, "scalar"))
                for name, value in zip(("claim", "trace"), reads, strict=True)]
        actions[key] = "challenge" if runner.step(pins)[0] else "close"
        if (watch := observer.get()) is not None:
            tick = runner.tick - 1
            slots = runner.states[tick % runner.depth]
            watch.append(dict(stage="volume", reader=key, tick=tick, action=actions[key],
                              slots=dict(zip(program["names"], map(engine.encoded, slots), strict=True))))
    return actions


def _read(bits, nodes, reader):
    from agent_shelf.prompt_ops.machine import run
    names = ("claim", "trace", "noise")
    scene = tuple(zip(names, map(int, bits)))
    output = run(nodes, scene, names)
    if (watch := observer.get()) is not None:
        from agent_shelf.prompt_ops.machine import records
        watch.append(dict(stage="reviewer", reader=reader, state=output["state"].copy(),
                          logits=[records()[p]["logit"] for p in output["prompts"]],
                          action=output["answer"]))
    return {"read": [output["state"][k] for k in ("u", "v")], "action": output["answer"]}


def reference_read(bits):
    from agent_shelf.prompt_ops.machine import program
    exact = program()
    exact[2][-1] = exact[3][-1] = "exact"
    return _read(bits, exact, "reference")


def compare(bits, *, reference=True):
    from agent_shelf.prompt_ops.machine import REVIEW, program
    case = {"bits": bits}
    if reference:
        case["reference"] = reference_read(bits)
    case["placed"] = _read(bits, REVIEW, "placed")
    case["shared"] = _read(bits, program(shared=True), "shared")
    return case


def describe(data, expand=False):
    if "operations" in data:
        return (f"{len(data['operations'])} names including aliases. Try levels pandora, "
                "levels check 010 or levels followed by any catalog path.\nText parts: "
                + ", ".join(data["parts"]) + "\nPandora: " + ", ".join(data["self"])
                + "\nUse coverage for gaps or levels --json for all names.")
    gap = "placeholder (no mapped implementation)"
    lines = [data["operation"] + " | " + (data["contract"] or gap)]
    for level, port in data["ports"].items():
        source = port["source"]
        if isinstance(source, list):
            source = ", ".join(source)
        lines.append(f"{level} [{port['status']}] {port['scope']}" + (f" ({source})" if source else ""))
    if data["argv"]:
        lines.append("Route: " + " ".join(data["argv"]))
    if data["steps"]:
        lines.append("Calls: " + " -> ".join(data["steps"]))
    for use in data["uses"]:
        lines.append(f"Board · {use['board']}  /  {use['step']}")
    if data["replay"]:
        bits = data.get("case", {}).get("bits", "000")
        lines.append(f"Binary replay · python -m pandora run {data['replay']} {bits}")
    if "case" in data:
        lines.append("Claim, trace, noise · " + bits)
        for key in ("reference", "placed", "shared"):
            result = data["case"][key]
            lines.append(f"{key} reads {result['read']} -> {result['action']}")
        lines.append("Recorded model reads with an exact comparator. No review action taken.")
        if "volume_actions" in data:
            lines.append("Volume on the same reads: " + ", ".join(
                f"{k} {v}" for k, v in data["volume_actions"].items()))
    lines.extend(summary(data["mirror"], expand))
    return "\n".join(lines)
