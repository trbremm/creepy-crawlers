"""Replay eight observed router leaves against the exact latch write port."""

import argparse
from collections import defaultdict
import gzip
import json
from pathlib import Path
import sys

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "volumes")]
from phase_write_probe import AMPLITUDE, FAST, LANES, PhaseReader
from router_field import COPIES, PLACEMENTS, SEEDS, SOURCE, Router, hearing, layout, live_labels
from volumes.artifact import build_artifact, load_program, verify_artifact
from volumes.engine import run


WIDTH = 8
TICKS = 22
STALE = 0.25
FIXTURES = {
    "early_address": {},
    "late_payload": {6: 0.5},
    "withdrawal": {6: 0.5},
    "repeat": {6: 0.5, 12: 0.5, 17: -0.5},
    "competitor": {6: 0.5},
}
ARMS = ("unpaired", "paired", "ungated")


def field_trace(model, labels, links, address, fixture):
    """Keep the original recurrence, with an extra read-only receiver in the collision."""
    copies = links.shape[1] // 14
    target = (6 + address) * copies
    if fixture == "competitor":
        links = torch.cat((links, links[:, target:target + copies]), dim=1)
    state = torch.zeros(1, 15, dtype=links.dtype)
    for tick in range(TICKS):
        live = fixture != "withdrawal" or tick < 5
        samples = model.logits(state, labels, links).sigmoid().reshape(-1, copies)
        receivers = samples.mean(dim=1)
        state = torch.cat((torch.full_like(state[:, :1], live), receivers[None, :14]), dim=1)
        yield dict(live=live, receivers=receivers.tolist(), leaf_samples=samples[6:].tolist())


def write_trace(rows, arm, fixture):
    reader = PhaseReader()
    marker = np.full(LANES, -AMPLITUDE)
    phase = -1
    payload = STALE
    used = False
    for tick, field in enumerate(rows):
        if tick == 0 or (fixture == "repeat" and tick in (9, 15)):
            reader.begin()
            used = False
        fresh = tick in FIXTURES[fixture]
        if fresh:
            payload = FIXTURES[fixture][tick]
            phase *= -1
        marker += FAST * (AMPLITUDE * phase - marker)
        active = [index for index, value in enumerate(field["receivers"][6:]) if value > 0.5]
        eligible = field["live"] and len(active) == 1 and not used
        if not eligible:
            confirmed = False
        elif arm == "paired":
            confirmed = reader.step(marker)
        else:
            confirmed = arm == "ungated" or fresh
        command = [0] * WIDTH
        if confirmed:
            command[active[0]] = 1 if payload > 0 else -1
            used = True
        yield dict(**field, active=active, fresh=fresh, payload=payload,
                   marker=marker.tolist() if arm == "paired" else None,
                   command=command)


def contract(width=WIDTH):
    latch = json.loads((ROOT / "volumes/examples/latch.json").read_text(encoding="utf-8"))
    inputs, nodes, outputs = {}, {}, {}
    for leaf in range(width):
        set_, clear = f"set_{leaf}", f"clear_{leaf}"
        inputs.update({set_: "flag", clear: "flag"})
        nodes[f"positive_{leaf}"] = {"op": "select", "inputs": [f"@{set_}", {"value": 1}, {"value": 0}]}
        nodes[f"write_{leaf}"] = {"op": "select", "inputs": [
            f"@{clear}", {"value": -1}, f"positive_{leaf}.out"
        ]}
        nodes[f"memory_{leaf}"] = {"use": "memory", "inputs": {
            "set": {"from": f"@{set_}", "delay": 1, "initial": False},
            "reset": {"from": f"@{clear}", "delay": 1, "initial": False},
        }}
        outputs[f"write_{leaf}"] = {"type": "scalar", "source": f"write_{leaf}.out"}
        outputs[f"held_{leaf}"] = {"type": "flag", "source": f"memory_{leaf}.held"}
    return dict(version=1, entry="port", modules={
        "port": dict(inputs=inputs, nodes=nodes, outputs=outputs),
        "memory": latch["modules"]["memory"],
    })


def exact_case(name, fixture, address, commands):
    inputs, checks = {}, []
    for leaf in range(WIDTH):
        inputs[f"set_{leaf}"] = dict(default=False, at={str(t): True for t, row in enumerate(commands)
                                                        if row[leaf] == 1})
        inputs[f"clear_{leaf}"] = dict(default=False, at={str(t): True for t, row in enumerate(commands)
                                                          if row[leaf] == -1})
        # Expectations depend only on the stimulus schedule and intended address.
        schedule = FIXTURES[fixture] if leaf == address and fixture in ("late_payload", "repeat") else {}
        held = False
        for tick in range(TICKS):
            previous = schedule.get(tick - 1)
            if previous is not None:
                held = previous > 0
            value = schedule.get(tick, 0)
            checks.extend((dict(tick=tick, port=f"write_{leaf}", equals=int(np.sign(value))),
                           dict(tick=tick, port=f"held_{leaf}", equals=held)))
    checks.sort(key=lambda check: check["tick"])
    return dict(name=name, ticks=TICKS, inputs=inputs, checks=checks)


def check_stimulus(rows, fixture, address):
    """Require the confounds to be present in the measured route."""
    if rows[4]["active"] != ([address, WIDTH] if fixture == "competitor" else [address]):
        raise ValueError(f"{fixture}/{address}: address did not arrive before the payload")
    if fixture == "withdrawal" and (rows[6]["active"] != [address] or rows[9]["active"]):
        raise ValueError(f"{fixture}/{address}: missing withdrawal tail or release")
    if fixture == "competitor" and rows[6]["active"] != [address, WIDTH]:
        raise ValueError(f"{fixture}/{address}: missing contention at the payload tick")


def check_case(descriptor, case):
    artifact = build_artifact(dict(descriptor, cases=[case]))
    compiled = artifact["cases"][0]
    mismatch = None
    try:
        verify_artifact(artifact)
    except ValueError as exc:
        mismatch = str(exc)
    trace = run(load_program(compiled["program"]), compiled["timeline"])
    return mismatch, [row[1::2] for row in trace]


@torch.no_grad()
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Fresh folder for raw traces and verifier descriptor")
    parser.add_argument("--replay", type=Path, help="Fresh JS replay path for the router page")
    args = parser.parse_args()
    args.output.mkdir()
    torch.set_num_threads(1)
    weights = json.loads(SOURCE.read_text(encoding="utf-8"))["weights"]
    models = {}
    for seed in SEEDS:
        model = Router()
        model.load_state_dict({key: torch.tensor(value) for key, value in weights[f"hyp:{seed}"].items()})
        model.radius.fill_(0.8)
        models[seed] = model

    descriptor = contract()
    checked, passing, failures, replay = {}, [], [], {}
    counts = defaultdict(lambda: [0, 0])
    raw_path = args.output / "traces.jsonl.gz"
    with raw_path.open("xb") as file, gzip.GzipFile(fileobj=file, mode="wb", mtime=0) as raw:
        for placement in PLACEMENTS:
            labels, _ = live_labels(3, 1000 + placement)
            for copies in COPIES:
                cloud = layout(3, copies, placement)
                for seed, model in models.items():
                    links = {arm: matrix for arm, matrix, _ in hearing(cloud, model)}
                    for address in range(WIDTH):
                        for fixture in FIXTURES:
                            for arm in ARMS:
                                route = links["paired" if arm == "paired" else "unpaired"]
                                observed = field_trace(model, labels[address:address + 1], route, address, fixture)
                                rows = list(write_trace(observed, arm, fixture))
                                check_stimulus(rows, fixture, address)
                                commands = tuple(tuple(row["command"]) for row in rows)
                                key = (fixture, address, commands)
                                if key not in checked:
                                    case = exact_case(f"{fixture}_{address}_{len(checked)}", fixture, address, commands)
                                    mismatch, held = check_case(descriptor, case)
                                    checked[key] = (case["name"], mismatch, held)
                                    if mismatch is None:
                                        passing.append(case)
                                name, mismatch, held = checked[key]
                                is_control_failure = arm == "ungated" and fixture != "competitor"
                                if (mismatch is not None) != is_control_failure:
                                    failures.append((arm, seed, placement, copies, address, fixture, mismatch))
                                count = counts[arm, fixture]
                                count[0] += mismatch is None
                                count[1] += 1
                                for row, bits in zip(rows, held):
                                    row["held"] = bits
                                result = dict(arm=arm, seed=seed, placement=placement, copies=copies,
                                              address=address, fixture=fixture, case=name, mismatch=mismatch, rows=rows)
                                raw.write((json.dumps(result, separators=(",", ":"), allow_nan=False) + "\n").encode())
                                if (seed, placement, copies, address) == (1, PLACEMENTS[0], 2, 3):
                                    fields = ("live", "fresh", "payload", "active", "receivers", "command", "held")
                                    replay.setdefault(fixture, {})[arm] = [
                                        {field: row[field] for field in fields} for row in rows
                                    ]

    for (arm, fixture), (passed, total) in counts.items():
        print(f"{arm:8s} {fixture:15s} {passed}/{total}")
    print(f"{len(checked)} distinct observed command/expectation cases")
    data = json.dumps(dict(descriptor, cases=passing), separators=(",", ":"), allow_nan=False)
    (args.output / "descriptor.json").write_text(data + "\n", encoding="utf-8")
    if failures:
        raise SystemExit(f"{len(failures)} unexpected results, first: {failures[0]}")
    if args.replay:
        with args.replay.open("x", encoding="utf-8", newline="\n") as file:
            file.write("// Generated by ribbon/tree/routed_latch_probe.py --replay\n")
            file.write("const routedLatchReplay = " + json.dumps(replay, separators=(",", ":")) + ";\n")


if __name__ == "__main__":
    main()
