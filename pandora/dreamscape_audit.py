"""Bounded regression audit. No device, service or existing run directory."""
import argparse
import json
import subprocess
from pathlib import Path
from .dreamscape import ROOT, play, roster, put, worker_command
from .dreamscape_sleep import run, sleeper_boards


def reads(folder, growing=False):
    boards = roster(growing, include_lumen=not growing)
    query = dict(boards=boards, states=json.loads((folder/"latest.json").read_bytes()))
    data = subprocess.check_output(worker_command(boards, "reads"), cwd=ROOT, timeout=300,
                                   input=json.dumps(query, allow_nan=False).encode())
    put(folder/"reads.json", json.dumps(json.loads(data), indent=2))


def audit(folder, growing=False, terrain=False):
    folder.mkdir(parents=True, exist_ok=False)
    boards = roster(growing, include_lumen=not growing)
    states = {}
    seed = 171217
    for i in range(6):
        if i == 5 and not growing:
            put(folder/"pre-dusk.json", json.dumps(states["lumen"], allow_nan=False))
        result = play(boards, states, i, seed, terrain=terrain)
        if i == 1 and result != play(boards, states, i, seed, terrain=terrain):
            raise ValueError("Fresh worker restart mismatch")
        if growing and i == 1:
            compact = sleeper_boards()
            slept = run(compact, states=states, sleep=True)
            after = run(compact, states=slept["states"], index=i, seed=seed+i, terrain=terrain)
            reference = run(boards, states=states, index=i, seed=seed+i, terrain=terrain)
            comparison = {}
            for name in boards:
                x, y = after["stats"][name], reference["stats"][name]
                changed = sum(a != b for a,b in zip(x["commands"], y["commands"], strict=True))
                comparison[name] = dict(slept["stats"][name], changed=changed,
                                        error=abs(x["forecast"]-y["forecast"]))
            put(folder/"sleep.json", json.dumps(comparison, indent=2))
        states = result["states"]
        put(folder/f"round-{i+1}.json", json.dumps(result["stats"], indent=2))
        put(folder/"latest.json", json.dumps(states, allow_nan=False))
        print(i+1, list(result["stats"]), flush=True)


def compact_audit(root):
    """Continue all three readers together through all six rooms, sleeping between them."""
    boards = sleeper_boards()
    terrain = "terrain" in json.loads((root/"growing-1/round-1.json").read_bytes())["aster_resonance"]["audit"]
    seed = 171217
    first = play(boards, {}, 0, seed, terrain=terrain)
    rows = [first["stats"]]
    state = first["states"]
    rests = []
    for i in range(1, 7):
        packed = run(boards, states=state, sleep=True)
        rests.append(packed["stats"])
        state = packed["states"]
        if i == 6:
            break
        query = dict(states=state, index=i, seed=seed+i, terrain=terrain)
        woke = run(boards, **query)
        if i == 1 and run(boards, **query) != woke:
            raise ValueError("Compact restart mismatch")
        rows.append(woke["stats"])
        state = woke["states"]
    query = dict(boards=boards, states=state)
    probes = json.loads(subprocess.check_output(worker_command(boards, "reads"), cwd=ROOT, timeout=600,
                        input=json.dumps(query, allow_nan=False).encode()))
    report = {}
    for name in boards:
        data = [r[name]["audit"] for r in rows]
        report[name] = dict(probes=probes[name], rests=[r[name] for r in rests],
                            samples=sum(a["samples"] for a in data),
                            changedRooms={k: sum(a["changed"][k] for a in data)
                                          for k in data[0]["changed"]},
                            forecast=[r[name]["forecast"] for r in rows])
    put(root/"compact.json", json.dumps(report, indent=2))


def summarize(root):
    """Only publish aggregate measurements and intervention counts."""
    report = {"seed": 171217}
    for group in ("standard", "growing"):
        folder = root/(group+"-1")
        rows = [json.loads((folder/f"round-{i}.json").read_bytes()) for i in range(1, 7)]
        probes = json.loads((folder/"reads.json").read_bytes())
        report[group] = {}
        for name in rows[0]:
            data = [row[name]["audit"] for row in rows]
            changed = {key: sum(a["changed"][key] for a in data)
                       for key in data[0].get("changed", {})}
            if not all(changed.values()):
                raise ValueError(f"{name} has a silent store {changed}")
            if "effortWrites" in data[0]:
                for path, effect in probes[name].items():
                    if not any(effect.values()):
                        raise ValueError(f"{name} has no detected response to resetting {path}")
            report[group][name] = dict(
                changedRooms=changed, probes=probes.get(name, {}),
                **{key: [a[key] for a in data] for key in data[0] if key != "changed"})
        if group == "growing":
            report["sleep"] = json.loads((folder/"sleep.json").read_bytes())
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--terrain", action="store_true")
    parser.add_argument("--compact", action="store_true")
    parser.add_argument("--reads", action="store_true")
    parser.add_argument("--growing", action="store_true")
    parser.add_argument("--summary", action="store_true")
    args = parser.parse_args()
    if args.compact:
        compact_audit(args.folder)
        raise SystemExit
    if args.summary:
        print(json.dumps(summarize(args.folder), indent=2))
        raise SystemExit
    if args.reads:
        reads(args.folder, args.growing)
    else:
        audit(args.folder, args.growing, args.terrain)
